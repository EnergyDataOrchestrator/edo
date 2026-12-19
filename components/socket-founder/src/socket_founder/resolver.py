"""The ROR funder resolver — funder knowledge as regimo statements.

Declarative, FEAT-015 paradigm: *which ROR v2 fields serve which regimo
slots* lives in one mapping table (:data:`ROR_FUNDER_MAPPING`), not in code
branches. ROR serves two sockets by decree; this one owns the *funder* side
(socket-publisher owns organizations behind publishers/contributors):

1. A direct ROR id resolves through
   ``https://api.ror.org/v2/organizations/<id>``; a name goes through the
   search endpoint (exact-name match wins; loud when several remain). Only
   records typed ``funder`` are accepted — search candidates are filtered
   and a direct non-funder record is refused loudly.
2. The record maps onto the regimo ``Funder`` slots (``name``, inlined typed
   ``identifier``) through one of two selectable methods (REF-011 Wave 2):
   ``bespoke`` (default — the declarative Python mapping table
   :data:`ROR_FUNDER_MAPPING`) or ``linkml-map`` (the declarative map
   ``schema/transformations/ror__to__regimo/`` executed via the shared
   runner).
3. The result is one :class:`~regimo_core.notifications.Statement` whose
   ``iri`` is the resolvable ROR URI (``https://ror.org/<id>``) and whose
   ``content`` is the LinkML instance — the payload contract the core's
   recorder consumes on ``edo.pid.v1``.

Loud everywhere (CF1-013 — no fabricated answers): an invalid ROR id, an
unknown record (HTTP 404), an HTTP error, a non-JSON/malformed body, a
non-funder record, a record missing its name, an identifier mismatch, and an
empty or ambiguous name search raise :class:`ResolverError` instead of
answering with silence. The transport is injectable (anything with
``get(url)`` returning a response-like object with ``status_code``/``json()``
— e.g. ``httpx.Client``) so tests run without network.

Only regimo schema slots are emitted; ROR fields without a regimo slot
(aliases, country, website, grant symbols) stay in the socket ontology for
the planned linkml-map slice rather than inventing target keys.
"""

from __future__ import annotations

import re
import urllib.parse
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Protocol, Tuple

from regimo_core.notifications import Statement
from regimo_core.pid import PIDRequest

ROR_API = "https://api.ror.org/v2/organizations/"
ROR_SEARCH = "https://api.ror.org/v2/organizations"
ROR_IRI_BASE = "https://ror.org/"

#: The registered transformation folder for the declarative ROR → regimo map
#: (REF-011, ``schema/transformations/ror__to__regimo/``).
ROR_TRANSFORMATION = "ror__to__regimo"

#: Accepted ROR funder resolution methods (REF-011 Wave 2).
FUNDER_METHODS = ("bespoke", "linkml-map")

#: The PID schemes this socket serves (a request for anything else is refused
#: loudly instead of being ignored).
FUNDER_SCHEMES = ("ror", "funder", "organization", "organisation", "org")

_ROR_RE = re.compile(r"^0[a-z0-9]{8}$")
_ROR_PREFIXES = (
    "https://ror.org/",
    "http://ror.org/",
    "ror.org/",
    "ror:",
)


@dataclass(frozen=True)
class FieldRule:
    """One regimo slot: source paths tried in order; first non-empty wins."""

    slot: str
    paths: Tuple[str, ...]


@dataclass(frozen=True)
class ServiceMapping:
    """One knowledge source: API prefixes + declarative field rules."""

    name: str
    api_prefix: str
    search_prefix: str
    fields: Tuple[FieldRule, ...]
    identifier_path: str = ""
    identifier_type: str = ""
    iri_base: str = ""
    required_types: Tuple[str, ...] = ()


#: ROR funder knowledge (paths relative to the ROR v2 record).
ROR_FUNDER_MAPPING = ServiceMapping(
    name="ror-funder",
    api_prefix=ROR_API,
    search_prefix=ROR_SEARCH,
    identifier_path="id",
    identifier_type="ror",
    iri_base=ROR_IRI_BASE,
    required_types=("funder",),
    fields=(
        FieldRule("name", ("names/?types=ror_display/value",)),
        FieldRule("name", ("names/?types=label/value",)),
        FieldRule("name", ("names/*/value",)),
    ),
)

SERVICE_MAPPINGS = (ROR_FUNDER_MAPPING,)


class ResolverError(RuntimeError):
    """Raised when a funder cannot be resolved honestly (loud, never silent)."""


class Transport(Protocol):
    """The HTTP half (duck-typed; satisfied by ``httpx.Client``)."""

    def get(self, url: str) -> Any: ...


def normalize_ror(ror_id: str) -> str:
    """Strip a known ROR prefix and canonicalise to the bare 9-char id."""
    value = (ror_id or "").strip()
    lowered = value.lower()
    for prefix in _ROR_PREFIXES:
        if lowered.startswith(prefix):
            value = value[len(prefix):].strip()
            break
    return value.rstrip("/").lower()


def _looks_like_ror_id(value: str) -> bool:
    return bool(_ROR_RE.match(normalize_ror(value)))


# -- path engine --------------------------------------------------------------


def _iter_path(source: Any, path: str):
    """Yield values at ``path``; supports dict keys, numeric indices, ``*``
    wildcards over lists and ``?field=value`` list selectors (match a field's
    value or an entry in a list-valued field, case-insensitive)."""
    nodes: List[Any] = [source]
    for part in path.split("/"):
        next_nodes: List[Any] = []
        for node in nodes:
            if isinstance(node, dict):
                if part in node:
                    next_nodes.append(node[part])
            elif isinstance(node, list):
                if part == "*":
                    next_nodes.extend(node)
                elif part.isdigit() and int(part) < len(node):
                    next_nodes.append(node[int(part)])
                elif part.startswith("?"):
                    key, _, expected = part[1:].partition("=")
                    for item in node:
                        if not isinstance(item, dict):
                            continue
                        candidate = item.get(key)
                        if isinstance(candidate, list):
                            matched = any(
                                str(value).casefold() == expected.casefold()
                                for value in candidate)
                        else:
                            matched = (candidate is not None and
                                       str(candidate).casefold() ==
                                       expected.casefold())
                        if matched:
                            next_nodes.append(item)
        nodes = next_nodes
        if not nodes:
            return
    for node in nodes:
        yield node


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


def _first_non_empty(source: Any, paths: Tuple[str, ...]) -> Any:
    for path in paths:
        for node in _iter_path(source, path):
            if node not in (None, ""):
                return node
    return None


def _map_fields(mapping: ServiceMapping, source: Any) -> Dict[str, Any]:
    content: Dict[str, Any] = {}
    for rule in mapping.fields:
        if rule.slot in content:
            continue
        value = _first_non_empty(source, rule.paths)
        if value not in (None, ""):
            content[rule.slot] = value
    return content


def _fetch_json(transport: Transport, url: str, what: str) -> Any:
    try:
        response = transport.get(url)
    except Exception as exc:
        raise ResolverError(f"{what}: transport error: {exc}") from exc
    status = getattr(response, "status_code", 200)
    if status == 404:
        raise ResolverError(
            f"{what}: not found (HTTP 404 at {url}) — no funder knowledge "
            f"to enrich (CF1-013: no fabricated answers)")
    if status >= 400:
        raise ResolverError(f"{what}: HTTP {status}")
    try:
        data = response.json()
    except Exception as exc:
        raise ResolverError(f"{what} is not JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ResolverError(f"{what} is not a JSON object")
    return data


class RORFunderResolver:
    """Resolves a ROR funder id (or name) into regimo Funder statements.

    ``method`` selects the record → regimo mapping (REF-011 Wave 2):
    ``bespoke`` (default — the Python mapping table :data:`ROR_FUNDER_MAPPING`)
    or ``linkml-map`` (the declarative map
    ``schema/transformations/ror__to__regimo/``, Funder derivation, via the
    shared runner). Verification, funder-type filtering, the loud name check
    and the identifier overwrite stay driver-side in both methods.
    """

    def __init__(self, transport: Optional[Transport] = None,
                 mapping: ServiceMapping = ROR_FUNDER_MAPPING,
                 method: str = "bespoke") -> None:
        if method not in FUNDER_METHODS:
            raise ResolverError(
                f"unknown ROR funder resolution method {method!r} — expected "
                f"one of {', '.join(FUNDER_METHODS)}")
        self._transport = transport
        self._mapping = mapping
        self._method = method

    @property
    def method(self) -> str:
        """The selected ROR funder transformation method."""
        return self._method

    # -- the public operations ----------------------------------------------------

    def resolve(self, ror_id: str) -> List[Statement]:
        """Resolve a direct ROR id into a regimo Funder statement."""
        ror_id = normalize_ror(ror_id)
        if not ror_id:
            raise ResolverError("a ROR funder request needs a ROR id to resolve")
        if not _ROR_RE.match(ror_id):
            raise ResolverError(
                f"not a valid ROR id: {ror_id!r} (expected 0 followed by 8 "
                f"alphanumerics, e.g. 018mejw64)")
        url = self._mapping.api_prefix + ror_id
        source = _fetch_json(self._http(), url, f"ROR record {ror_id}")
        return [self._statement_from_record(source, ror_id)]

    def resolve_name(self, name: str) -> List[Statement]:
        """Resolve a funder name through ROR search (loud on doubt)."""
        name = (name or "").strip()
        if not name:
            raise ResolverError("a ROR funder name resolution needs a name")
        url = (self._mapping.search_prefix + "?" +
               urllib.parse.urlencode({"query": name}))
        source = _fetch_json(self._http(), url,
                             f"ROR funder search for {name!r}")
        raw_items = source.get("items")
        if raw_items is None:
            raw_items = []
        if not isinstance(raw_items, list):
            raise ResolverError(
                f"ROR funder search for {name!r} returned a malformed "
                f"'items' value")
        candidates = [item for item in raw_items if isinstance(item, dict)]
        if self._mapping.required_types:
            candidates = [item for item in candidates
                          if self._has_required_types(item)]
        if not candidates:
            kind = ("funder " if self._mapping.required_types else "")
            raise ResolverError(
                f"no ROR {kind}match for {name!r} — refusing to fabricate "
                f"a funder")
        target = name.casefold()
        exact = [item for item in candidates
                 if target in {value.casefold()
                               for value in self._names_of(item)}]
        if len(exact) == 1:
            chosen = exact[0]
        elif len(exact) > 1:
            raise ResolverError(
                f"ambiguous ROR match for {name!r}: {len(exact)} exact "
                f"matches ({self._describe_candidates(exact)}) — supply a "
                f"ROR id")
        elif len(candidates) == 1:
            chosen = candidates[0]
        else:
            raise ResolverError(
                f"ambiguous ROR match for {name!r}: {len(candidates)} "
                f"candidates ({self._describe_candidates(candidates)}) — "
                f"supply a ROR id")
        ror_id = normalize_ror(str(
            chosen.get(self._mapping.identifier_path) or ""))
        if not ror_id or not _ROR_RE.match(ror_id):
            raise ResolverError(
                f"ROR funder search for {name!r} returned a candidate "
                f"without a valid id "
                f"({chosen.get(self._mapping.identifier_path)!r})")
        return [self._statement_from_record(chosen, ror_id)]

    def resolve_payload(self, payload: Dict[str, Any]) -> List[Statement]:
        """Resolve a socket-founder request payload (loud on every gap)."""
        if not isinstance(payload, dict):
            raise ResolverError(
                f"malformed socket-founder request: expected a mapping, "
                f"got {type(payload).__name__}")
        if _is_request_form(payload):
            request = _parse_request(payload)
            sought = request.sought.strip().casefold()
            if sought not in FUNDER_SCHEMES:
                raise ResolverError(
                    f"socket-founder serves {FUNDER_SCHEMES} requests, not "
                    f"{request.sought!r} — refuse loudly, never half-serve")
            return self._resolve_from_known(dict(request.known or {}),
                                            handle=request.handle)
        pid_kind = str(payload.get("pid_kind") or "").strip().casefold()
        if pid_kind and pid_kind not in FUNDER_SCHEMES:
            raise ResolverError(
                f"socket-founder serves {FUNDER_SCHEMES} requests, not "
                f"{pid_kind!r} — refuse loudly, never half-serve")
        known = payload.get("known")
        if not isinstance(known, dict) or not known:
            raise ResolverError(
                "malformed socket-founder request: expected a non-empty "
                "'known' mapping (e.g. {\"funder_name\": ...})")
        return self._resolve_from_known(known)

    # -- steps ---------------------------------------------------------------------

    def _resolve_from_known(self, known: Dict[str, Any],
                            handle: str = "") -> List[Statement]:
        ror_id = _known_ror(known)
        if not ror_id and handle and _looks_like_ror_id(handle):
            ror_id = handle
        if ror_id:
            return self.resolve(ror_id)
        name = ""
        for key in ("funder_name", "funder", "name",
                    "organization_name", "organisation_name"):
            value = known.get(key)
            if isinstance(value, str) and value.strip():
                name = value.strip()
                break
        if not name and handle:
            name = handle.strip()
        if not name:
            raise ResolverError(
                f"malformed socket-founder request: 'known' carries "
                f"neither a ROR id nor a funder name (got keys "
                f"{sorted(known)})")
        return self.resolve_name(name)

    def _http(self) -> Transport:
        if self._transport is None:
            import httpx
            self._transport = httpx.Client(timeout=30.0,
                                           follow_redirects=True)
        return self._transport

    def _statement_from_record(self, source: Any,
                               ror_id: str) -> Statement:
        if not isinstance(source, dict):
            raise ResolverError(
                f"{self._mapping.name} record for {ror_id} is not a JSON "
                f"object")
        self._verify_identifier(source, ror_id)
        self._check_required_types(
            source, f"{self._mapping.name} record {ror_id}")
        if self._method == "linkml-map":
            content = self._transform_linkml_map(source, ror_id)
        else:
            content = _map_fields(self._mapping, source)
        if not content.get("name"):
            raise ResolverError(
                f"{self._mapping.name} record {ror_id} carries no name — "
                f"refusing to emit a funder without a name")
        content["identifier"] = {
            "identifier_value": ror_id,
            "identifier_type": self._mapping.identifier_type or "ror",
        }
        return Statement(iri=self._mapping.iri_base + ror_id,
                         content=content)

    def _transform_linkml_map(self, source: Any,
                              ror_id: str) -> Dict[str, Any]:
        """Run the declarative ROR → regimo map through the shared runner.

        The mapping rules (R1–R4) live in
        ``schema/transformations/ror__to__regimo/``; this driver only fetches,
        verifies (identifier, funder types, loud name check) and wraps the
        result. Both derivations share ``populated_from: RorRecord``, so the
        ``Funder`` derivation is selected explicitly.
        """
        try:
            from regimo_core.socket import MapRunError, run_transformation
        except ImportError as exc:
            raise ResolverError(
                f"ROR linkml-map transformation unavailable: {exc}") from exc
        try:
            result = run_transformation(
                ROR_TRANSFORMATION, source, class_derivation="Funder")
        except MapRunError as exc:
            raise ResolverError(
                f"{self._mapping.name} record {ror_id} transformation "
                f"failed: {exc}") from exc
        if not isinstance(result, dict):
            raise ResolverError(
                f"{self._mapping.name} record {ror_id} transformation "
                f"returned {type(result).__name__} instead of a mapping")
        return result

    def _verify_identifier(self, source: Any, ror_id: str) -> None:
        if not self._mapping.identifier_path:
            return
        recorded = _get_path(source, self._mapping.identifier_path)
        recorded = str(recorded).strip() if recorded is not None else ""
        if not recorded:
            raise ResolverError(
                f"{self._mapping.name} record for {ror_id} carries no "
                f"identifier at {self._mapping.identifier_path!r} — "
                f"refusing to enrich a funder I cannot identify")
        if normalize_ror(recorded) != ror_id:
            raise ResolverError(
                f"ROR mismatch: requested {ror_id!r} but the "
                f"{self._mapping.name} record identifies {recorded!r} — "
                f"this knowledge belongs to a different organization")

    def _check_required_types(self, record: Dict[str, Any],
                              what: str) -> None:
        if not self._mapping.required_types:
            return
        types = record.get("types")
        if not isinstance(types, list):
            raise ResolverError(
                f"{what} carries no 'types' list — cannot verify it is a "
                f"{'/'.join(self._mapping.required_types)} record")
        if not self._has_required_types(record):
            present = sorted({str(t).casefold() for t in types})
            raise ResolverError(
                f"{what} is not a "
                f"{'/'.join(self._mapping.required_types)} record (types: "
                f"{present}) — refusing to emit it")

    def _has_required_types(self, record: Dict[str, Any]) -> bool:
        types = record.get("types")
        if not isinstance(types, list):
            return False
        present = {str(t).casefold() for t in types if str(t).strip()}
        return all(str(required).casefold() in present
                   for required in self._mapping.required_types)

    @staticmethod
    def _names_of(item: Dict[str, Any]) -> List[str]:
        names = item.get("names")
        if not isinstance(names, list):
            return []
        values: List[str] = []
        for name in names:
            if isinstance(name, dict):
                value = str(name.get("value") or "").strip()
                if value:
                    values.append(value)
        return values

    def _describe_candidates(self, items: List[Dict[str, Any]]) -> str:
        parts: List[str] = []
        for item in items[:5]:
            rid = normalize_ror(str(
                item.get(self._mapping.identifier_path) or ""))
            names = self._names_of(item)
            label = names[0] if names else "?"
            parts.append(f"{rid or '?'} {label!r}")
        if len(items) > 5:
            parts.append(f"… (+{len(items) - 5})")
        return "; ".join(parts)


# -- payload helpers ----------------------------------------------------------


def _is_request_form(payload: Dict[str, Any]) -> bool:
    return ("request" in payload or "kind" in payload
            or "notification_id" in payload)


def _parse_request(payload: Dict[str, Any]) -> PIDRequest:
    try:
        return PIDRequest.from_payload(payload)
    except Exception as exc:
        raise ResolverError(f"malformed pid-request payload: {exc}") from exc


def _known_ror(known: Dict[str, Any]) -> str:
    if not isinstance(known, dict):
        return ""
    for key in ("ror", "ror_id"):
        value = known.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    identifier = known.get("identifier")
    if isinstance(identifier, dict) and \
            str(identifier.get("identifier_type") or "").strip().casefold() \
            == "ror":
        value = identifier.get("identifier_value")
        if isinstance(value, str) and value.strip():
            return value.strip()
    handle = known.get("handle")
    if isinstance(handle, str) and _looks_like_ror_id(handle):
        return handle.strip()
    return ""
