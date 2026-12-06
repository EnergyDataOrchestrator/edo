"""The PIDINST resolver — handle.net → instrument knowledge as regimo statements.

Declarative, FEAT-015 paradigm: the knowledge about *which service serves
which fields* lives in one mapping table (:data:`SERVICE_MAPPINGS`), not in
code branches. One round per handle:

1. ``https://hdl.handle.net/api/handles/<handle>`` resolves the PIDINST to a
   URL (the 10320/loc redirection, read from the handle record's ``URL``
   value).
2. The first :class:`ServiceMapping` whose ``url_prefix`` matches the
   resolved URL fetches the source record and maps its fields onto the slots
   of the regimo ``Sensor`` class (schema: ``schema/target_models/regimo/
   regimo-schema.yaml``).
3. The result is one :class:`~regimo_core.notifications.Statement` whose
   ``iri`` is the stable instrument IRI (``https://hdl.handle.net/<handle>``)
   and whose ``content`` is the LinkML instance — exactly the payload contract
   the core's recorder consumes on ``edo.pid.v1``.

Loud everywhere (CF1-013 — no fabricated answers): an unresolvable handle, an
unmapped service URL, a source record missing its identifier or one whose
recorded persistent identifier disagrees with the requested handle raises
instead of answering with silence. The transport is injectable (anything with
a ``get(url)`` returning a response-like object with ``status_code``/``json()``
— e.g. ``httpx.Client``) so tests run without network.

The mapping table is deliberately small and inspectable; promoting it into a
linkml-map under ``schema/transformations/`` (with a LinkML description of the
source records) is the planned next slice — see the socket's ontology README.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Protocol

from regimo_core.notifications import Statement
from regimo_core.pid import instrument_iri

HANDLE_API = "https://hdl.handle.net/api/handles/"

#: The regimo Sensor slots the resolver fills (subset of
#: schema/target_models/regimo/regimo-schema.yaml). ``identifier`` is the
#: inlined typed Identifier (``identifier_value`` + ``identifier_type``); a
#: PIDINST handle is an ePIC handle, hence ``identifier_type: handle``.
SENSOR_SLOTS = ("title", "model", "manufacturer", "serial_number",
                "sensor_type", "description", "identifier")


@dataclass(frozen=True)
class ServiceMapping:
    """One knowledge source: URL prefix + declarative field paths.

    ``fields`` maps a regimo Sensor slot to source paths tried in order
    (``/``-joined into the source JSON; the first non-empty value wins;
    numeric segments index into JSON arrays). ``identifier_field`` names the
    source path that must repeat the requested handle — the resolver verifies
    it (an enrichment must never attach knowledge of a *different*
    instrument). When ``api_prefix`` is set, the resolved URL's prefix
    (``url_prefix``) is replaced by it before fetching — for sources whose
    handle resolves to the human page but whose record lives under an API
    path (B2INST: ``/records/<id>`` → ``/api/records/<id>``).
    """

    name: str
    url_prefix: str
    fields: Dict[str, List[str]]
    identifier_path: str = ""
    api_prefix: str = ""


#: The declarative PIDINST knowledge sources (extend per slice, loud gap).
SERVICE_MAPPINGS = (
    ServiceMapping(
        name="kit-sms",
        url_prefix="https://sms.atmohub.kit.edu/backend/api/v1/devices/",
        fields={
            "title": ["data/attributes/short_name",
                      "data/attributes/long_name"],
            "model": ["data/attributes/model"],
            "manufacturer": ["data/attributes/manufacturer_name"],
            "serial_number": ["data/attributes/serial_number"],
            "sensor_type": ["data/attributes/device_type_name"],
            "description": ["data/attributes/description"],
        },
        identifier_path="data/attributes/persistent_identifier",
    ),
    ServiceMapping(
        name="b2inst",
        url_prefix="https://b2inst.gwdg.de/records/",
        api_prefix="https://b2inst.gwdg.de/api/records/",
        fields={
            "title": ["metadata/Name"],
            "manufacturer": ["metadata/Manufacturer/0/manufacturerName"],
            # the schema range is uriorcurie — the SMS CV equipment-type URI,
            # never the plain name (a name would become a relative IRI)
            "sensor_type": [
                "metadata/InstrumentType/0/instrumentTypeIdentifier/"
                "instrumentTypeIdentifierValue"],
        },
        identifier_path="metadata/Identifier/identifierValue",
    ),
)


class ResolverError(RuntimeError):
    """Raised when a handle cannot be resolved honestly (loud, never silent)."""


class Transport(Protocol):
    """The HTTP half (duck-typed; satisfied by ``httpx.Client``)."""

    def get(self, url: str) -> Any: ...


class PIDINSTResolver:
    """Resolves a PIDINST handle into regimo Sensor statements."""

    def __init__(self, transport: Optional[Transport] = None,
                 handle_api: str = HANDLE_API,
                 mappings=SERVICE_MAPPINGS) -> None:
        if transport is None:
            import httpx
            transport = httpx.Client(timeout=30.0, follow_redirects=True)
        self._transport = transport
        self._handle_api = handle_api
        self._mappings = mappings

    # -- the one public operation ------------------------------------------------

    def resolve(self, handle: str) -> List[Statement]:
        """Resolve ``handle`` into regimo statements (loud on every gap)."""
        handle = (handle or "").strip()
        if not handle:
            raise ResolverError("a pid request needs a handle to resolve")
        url = self._resolve_handle_url(handle)
        mapping = self._mapping_for(url)
        source = self._get_json(mapping, url)
        content = self._map_fields(mapping, source)
        self._verify_identifier(mapping, source, handle)
        # the handle itself is verified knowledge — the typed Identifier of
        # the sensor (a PIDINST handle is an ePIC handle, "identifier_type:
        # handle"); everything else comes from the mapped record.
        content["identifier"] = {"identifier_value": handle,
                                 "identifier_type": "handle"}
        return [Statement(iri=instrument_iri(handle), content=content)]

    # -- steps ---------------------------------------------------------------------

    def _resolve_handle_url(self, handle: str) -> str:
        response = self._transport.get(self._handle_api + handle)
        if getattr(response, "status_code", 200) == 404:
            raise ResolverError(
                f"handle {handle!r} is not registered at {self._handle_api} "
                f"— no knowledge to enrich (CF1-013: no fabricated answers)")
        data = self._json(response, f"handle record of {handle}")
        values = data.get("values") or []
        for value in values:
            if str(value.get("type", "")).upper() == "URL":
                resolved = str(value.get("data", {}).get("value", "")).strip()
                if resolved:
                    return resolved
        raise ResolverError(
            f"handle {handle!r} carries no URL value — cannot locate the "
            f"instrument record")

    def _mapping_for(self, url: str) -> ServiceMapping:
        for mapping in self._mappings:
            if url.startswith(mapping.url_prefix):
                return mapping
        known = ", ".join(m.name for m in self._mappings) or "none"
        raise ResolverError(
            f"resolved URL {url!r} matches no PIDINST service mapping "
            f"(known services: {known}) — extend SERVICE_MAPPINGS, never "
            f"fabricate")

    def _get_json(self, mapping: ServiceMapping, url: str) -> Any:
        if mapping.api_prefix:
            url = mapping.api_prefix + url[len(mapping.url_prefix):]
        response = self._transport.get(url)
        return self._json(response, f"{mapping.name} record {url}")

    @staticmethod
    def _json(response: Any, what: str) -> Any:
        status = getattr(response, "status_code", 200)
        if status >= 400:
            raise ResolverError(f"{what}: HTTP {status}")
        try:
            return response.json()
        except Exception as exc:
            raise ResolverError(f"{what} is not JSON: {exc}") from exc

    def _map_fields(self, mapping: ServiceMapping, source: Any) -> Dict[str, Any]:
        content: Dict[str, Any] = {}
        for slot, paths in mapping.fields.items():
            value = self._first_non_empty(source, paths)
            if value not in (None, ""):
                content[slot] = value
        return content

    @staticmethod
    def _first_non_empty(source: Any, paths: List[str]) -> Any:
        for path in paths:
            node: Any = source
            ok = True
            for part in path.split("/"):
                if isinstance(node, dict) and part in node:
                    node = node[part]
                elif isinstance(node, list) and part.isdigit() \
                        and int(part) < len(node):
                    node = node[int(part)]
                else:
                    ok = False
                    break
            if ok and node not in (None, ""):
                return node
        return None

    def _verify_identifier(self, mapping: ServiceMapping,
                           source: Any, handle: str) -> None:
        if not mapping.identifier_path:
            return
        recorded = self._first_non_empty(source, [mapping.identifier_path])
        if recorded is None:
            raise ResolverError(
                f"{mapping.name} record for {handle} carries no persistent "
                f"identifier at {mapping.identifier_path!r} — refusing to "
                f"enrich an instrument I cannot identify")
        if str(recorded).strip() != handle:
            raise ResolverError(
                f"handle mismatch: requested {handle!r} but the "
                f"{mapping.name} record identifies {str(recorded).strip()!r} "
                f"— this knowledge belongs to a different instrument")


def sensor_statement(handle: str, content: Dict[str, Any]) -> Statement:
    """Convenience: one Sensor statement under the handle's stable IRI."""
    return Statement(iri=instrument_iri(handle), content=content)
