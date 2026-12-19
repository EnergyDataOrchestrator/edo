"""The ORCID/ROR resolver — person and organization knowledge as regimo statements.

Declarative, FEAT-015 paradigm: *which service fields serve which regimo
slots* lives in mapping tables (:data:`ORCID_MAPPING`, :data:`ROR_MAPPING`),
not in code branches. Two authorities:

* **ORCID** public API (``https://pub.orcid.org/v3.0/``) — persons. A direct
  ORCID iD resolves through ``/v3.0/<orcid>``; a name (plus optional
  affiliation) goes through the expanded-search endpoint and, loud on
  ambiguity, resolves the single match. The result maps onto the regimo
  ``Person`` slots (``name``, ``affiliated_with``, inlined typed
  ``identifier``).
* **ROR** REST API (v2, ``https://api.ror.org/v2/organizations``) —
  organizations behind publishers and contributors. A direct ROR id resolves
  through ``/v2/organizations/<id>``; a name goes through the search endpoint
  (exact-name match wins, loud when several remain). The result maps onto the
  regimo ``Organization`` slots (``name``, inlined typed ``identifier``).

The result is one :class:`~regimo_core.notifications.Statement` whose ``iri``
is the resolvable authority URI (``https://orcid.org/<id>``,
``https://ror.org/<id>``) and whose ``content`` is the LinkML instance — the
payload contract the core's recorder consumes on ``edo.pid.v1``.

Loud everywhere (CF1-013 — no fabricated answers): invalid identifiers,
unknown records (HTTP 404), HTTP errors, non-JSON/malformed bodies, records
missing a name, identifier mismatches, and ambiguous or empty name searches
raise :class:`ResolverError` instead of answering with silence. The transport
is injectable (anything with ``get(url)`` returning a response-like object
with ``status_code``/``json()`` — e.g. ``httpx.Client``) so tests run without
network; the real client sends ``Accept: application/json`` (the ORCID API
needs it to answer JSON).

Only regimo schema slots are emitted; source fields without a regimo slot
(aliases, country, website, works, …) stay in the socket ontology for the
planned linkml-map slice rather than inventing target keys.
"""

from __future__ import annotations

import re
import urllib.parse
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Protocol, Tuple

from regimo_core.notifications import Statement
from regimo_core.pid import PIDRequest

ORCID_API = "https://pub.orcid.org/v3.0/"
ORCID_SEARCH = "https://pub.orcid.org/v3.0/expanded-search/"
ROR_API = "https://api.ror.org/v2/organizations/"
ROR_SEARCH = "https://api.ror.org/v2/organizations"
ORCID_IRI_BASE = "https://orcid.org/"
ROR_IRI_BASE = "https://ror.org/"

#: The PID schemes this socket serves (a request for anything else is refused
#: loudly instead of being ignored).
ORCID_SCHEMES = ("orcid", "person")
ROR_SCHEMES = ("ror", "organization", "organisation", "org")

#: The registered transformation folder for the procedural ORCID → regimo map
#: (REF-012, ``schema/transformations/orcid__to__regimo/``).
ORCID_TRANSFORMATION = "orcid__to__regimo"

#: Accepted ORCID resolution methods (REF-012 Wave 2).
ORCID_METHODS = ("bespoke", "java-class")

#: The registered transformation folder for the declarative ROR → regimo map
#: (REF-011, ``schema/transformations/ror__to__regimo/``).
ROR_TRANSFORMATION = "ror__to__regimo"

#: Accepted ROR resolution methods (REF-011 Wave 2).
ROR_METHODS = ("bespoke", "linkml-map")

_ORCID_RE = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")
_ROR_RE = re.compile(r"^0[a-z0-9]{8}$")
_ORCID_PREFIXES = (
    "https://orcid.org/",
    "http://orcid.org/",
    "orcid.org/",
    "orcid:",
)
_ROR_PREFIXES = (
    "https://ror.org/",
    "http://ror.org/",
    "ror.org/",
    "ror:",
)


@dataclass(frozen=True)
class FieldRule:
    """One regimo slot: source paths tried in order; first non-empty wins.

    When ``join`` is set, the paths are *components* of one value (each
    path's first non-empty value is collected and joined with ``join``)
    instead of fallback alternatives — e.g. ``given-names`` + ``family-name``
    into one person name.
    """

    slot: str
    paths: Tuple[str, ...]
    join: str = ""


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
    affiliation_path: str = ""


#: ORCID person knowledge (paths relative to the v3.0 person record).
ORCID_MAPPING = ServiceMapping(
    name="orcid",
    api_prefix=ORCID_API,
    search_prefix=ORCID_SEARCH,
    identifier_path="orcid-identifier/path",
    identifier_type="orcid",
    iri_base=ORCID_IRI_BASE,
    fields=(
        FieldRule("name", ("person/name/credit-name/value",)),
        FieldRule("name", ("person/name/given-names/value",
                           "person/name/family-name/value"), join=" "),
    ),
    affiliation_path=(
        "activities-summary/employments/affiliation-group/*/summaries/*/"
        "employment-summary"),
)

#: ROR organization knowledge (paths relative to the ROR v2 record).
ROR_MAPPING = ServiceMapping(
    name="ror",
    api_prefix=ROR_API,
    search_prefix=ROR_SEARCH,
    identifier_path="id",
    identifier_type="ror",
    iri_base=ROR_IRI_BASE,
    fields=(
        FieldRule("name", ("names/?types=ror_display/value",)),
        FieldRule("name", ("names/?types=label/value",)),
        FieldRule("name", ("names/*/value",)),
    ),
)

SERVICE_MAPPINGS = (ORCID_MAPPING, ROR_MAPPING)


class ResolverError(RuntimeError):
    """Raised when a PID cannot be resolved honestly (loud, never silent)."""


class Transport(Protocol):
    """The HTTP half (duck-typed; satisfied by ``httpx.Client``)."""

    def get(self, url: str) -> Any: ...


# -- identifier normalisation -------------------------------------------------


def normalize_orcid(orcid: str) -> str:
    """Strip a known ORCID prefix and canonicalise the check digit."""
    value = (orcid or "").strip()
    lowered = value.lower()
    for prefix in _ORCID_PREFIXES:
        if lowered.startswith(prefix):
            value = value[len(prefix):].strip()
            break
    return value.rstrip("/").upper()


def normalize_ror(ror_id: str) -> str:
    """Strip a known ROR prefix and canonicalise to the bare 9-char id."""
    value = (ror_id or "").strip()
    lowered = value.lower()
    for prefix in _ROR_PREFIXES:
        if lowered.startswith(prefix):
            value = value[len(prefix):].strip()
            break
    return value.rstrip("/").lower()


def split_name(name: str) -> Tuple[str, str]:
    """Split a display name into ``(given, family)``.

    Supports ``"Jane Doe"`` and ``"Doe, Jane"``; a single-token name yields
    an empty family part (the search caller refuses it loudly — a one-word
    identity search is not a reliable match).
    """
    value = " ".join((name or "").split())
    if not value:
        return "", ""
    if "," in value:
        family, _, given = value.partition(",")
        return " ".join(given.split()), " ".join(family.split())
    parts = value.split(" ")
    if len(parts) == 1:
        return parts[0], ""
    return " ".join(parts[:-1]), parts[-1]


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
    """Simple single value at ``path`` (no wildcard/selector)."""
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


def _fetch_json(transport: Transport, url: str, what: str) -> Any:
    try:
        response = transport.get(url)
    except Exception as exc:
        raise ResolverError(f"{what}: transport error: {exc}") from exc
    status = getattr(response, "status_code", 200)
    if status == 404:
        raise ResolverError(
            f"{what}: not found (HTTP 404 at {url}) — no knowledge to "
            f"enrich (CF1-013: no fabricated answers)")
    if status >= 400:
        raise ResolverError(f"{what}: HTTP {status}")
    try:
        data = response.json()
    except Exception as exc:
        raise ResolverError(f"{what} is not JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ResolverError(f"{what} is not a JSON object")
    return data


def _map_fields(mapping: ServiceMapping, source: Any) -> Dict[str, Any]:
    content: Dict[str, Any] = {}
    for rule in mapping.fields:
        if rule.slot in content:
            continue
        if rule.join:
            values = []
            for path in rule.paths:
                value = _first_non_empty(source, (path,))
                if value not in (None, ""):
                    values.append(str(value).strip())
            if values:
                content[rule.slot] = rule.join.join(values)
        else:
            value = _first_non_empty(source, rule.paths)
            if value not in (None, ""):
                content[rule.slot] = value
    return content


def _query_value(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


# -- ORCID --------------------------------------------------------------------


class ORCIDResolver:
    """Resolves an ORCID iD (or name + affiliation) into Person statements."""

    def __init__(self, transport: Optional[Transport] = None,
                 mapping: ServiceMapping = ORCID_MAPPING,
                 method: str = "bespoke") -> None:
        if method not in ORCID_METHODS:
            raise ResolverError(
                f"unknown ORCID resolution method {method!r} — expected one "
                f"of {', '.join(ORCID_METHODS)}")
        self._transport = transport
        self._mapping = mapping
        self._method = method

    @property
    def method(self) -> str:
        """The selected ORCID transformation method."""
        return self._method

    def resolve(self, orcid: str) -> List[Statement]:
        """Resolve a direct ORCID iD into regimo Person statements."""
        orcid = normalize_orcid(orcid)
        if not orcid:
            raise ResolverError("an ORCID request needs an ORCID iD to resolve")
        if not _ORCID_RE.match(orcid):
            raise ResolverError(
                f"not a valid ORCID iD: {orcid!r} (expected "
                f"0000-0000-0000-0000 form)")
        url = self._mapping.api_prefix + orcid
        source = _fetch_json(self._http(), url,
                             f"ORCID record {orcid}")
        if self._method == "java-class":
            self._verify_identifier(source, orcid)
            content = self._transform_java_class(source, orcid)
        else:
            content = _map_fields(self._mapping, source)
            self._verify_identifier(source, orcid)
            if not content.get("name"):
                raise ResolverError(
                    f"ORCID record {orcid} carries no name — refusing to emit "
                    f"a person statement without a name")
            organization = self._map_affiliation(source)
            if organization is not None:
                content["affiliated_with"] = organization
        content["identifier"] = {"identifier_value": orcid,
                                 "identifier_type": "orcid"}
        return [Statement(iri=ORCID_IRI_BASE + orcid, content=content)]

    def _transform_java_class(self, source: Any, orcid: str) -> Dict[str, Any]:
        """Run the generated ORCID → regimo Java class through the shared runner.

        The mapping rules (O1–O6) live in
        ``schema/transformations/orcid__to__regimo/`` (plan + generated Java
        class); this driver only fetches, verifies and wraps the result.
        """
        try:
            from regimo_core.socket import MapRunError, run_transformation
        except ImportError as exc:
            raise ResolverError(
                f"ORCID java-class transformation unavailable: {exc}") from exc
        try:
            result = run_transformation(ORCID_TRANSFORMATION, source)
        except MapRunError as exc:
            raise ResolverError(
                f"ORCID record {orcid} transformation failed: {exc}") from exc
        if not isinstance(result, dict):
            raise ResolverError(
                f"ORCID record {orcid} transformation returned "
                f"{type(result).__name__} instead of a mapping")
        return result

    def resolve_name(self, name: str,
                     affiliation: str = "") -> List[Statement]:
        """Resolve a name (and optional affiliation) through ORCID search.

        The expanded-search endpoint is queried with the verified field
        names (``given-names``, ``family-name`` singular,
        ``affiliation-org-name``). Exactly one match resolves its record;
        zero or several matches raise :class:`ResolverError`.
        """
        name = (name or "").strip()
        if not name:
            raise ResolverError("an ORCID name resolution needs a name")
        given, family = split_name(name)
        if not given or not family:
            raise ResolverError(
                f"ORCID name search needs both a given name and a family "
                f"name; got {name!r} — provide a full name or an ORCID iD")
        conditions = [
            f'given-names:"{_query_value(given)}"',
            f'family-name:"{_query_value(family)}"',
        ]
        affiliation = (affiliation or "").strip()
        if affiliation:
            conditions.append(
                f'affiliation-org-name:"{_query_value(affiliation)}"')
        query = " AND ".join(conditions)
        url = (self._mapping.search_prefix + "?" +
               urllib.parse.urlencode({"q": query, "rows": 5}))
        source = _fetch_json(self._http(), url,
                             f"ORCID search for {name!r}")
        raw_results = source.get("expanded-result")
        if raw_results is None:
            raw_results = []
        if not isinstance(raw_results, list):
            raise ResolverError(
                f"ORCID search for {name!r} returned a malformed "
                f"'expanded-result' value")
        num_found_raw = source.get("num-found", len(raw_results))
        try:
            num_found = int(num_found_raw)
        except (TypeError, ValueError) as exc:
            raise ResolverError(
                f"ORCID search for {name!r} returned a malformed "
                f"'num-found' value {num_found_raw!r}") from exc
        if not raw_results or num_found == 0:
            where = f" at {affiliation!r}" if affiliation else ""
            raise ResolverError(
                f"no ORCID match for {name!r}{where} — refusing to "
                f"fabricate an identity")
        if num_found > 1 or len(raw_results) > 1:
            ids = sorted({
                str(item.get("orcid-id") or "").strip()
                for item in raw_results if isinstance(item, dict)
            } - {""})
            raise ResolverError(
                f"ambiguous ORCID match for {name!r}: "
                f"{max(num_found, len(raw_results))} candidates "
                f"({', '.join(ids) or 'no ids'}) — supply an ORCID iD or a "
                f"more specific affiliation")
        result = raw_results[0]
        if not isinstance(result, dict):
            raise ResolverError(
                f"ORCID search for {name!r} returned a malformed candidate")
        orcid = str(result.get("orcid-id") or "").strip()
        if not orcid:
            raise ResolverError(
                f"ORCID search for {name!r} returned a candidate without "
                f"an orcid-id")
        return self.resolve(orcid)

    def resolve_payload(self, payload: Dict[str, Any]) -> List[Statement]:
        """Resolve an ORCID-only request payload."""
        if not isinstance(payload, dict):
            raise ResolverError(
                f"malformed socket-publisher request: expected a mapping, "
                f"got {type(payload).__name__}")
        if _is_request_form(payload):
            request = _parse_request(payload)
            sought = request.sought.strip().casefold()
            if sought not in ORCID_SCHEMES:
                raise ResolverError(
                    f"ORCID resolver serves {ORCID_SCHEMES} requests, not "
                    f"{request.sought!r} — refuse loudly, never half-serve")
            return self._resolve_from_known(dict(request.known or {}),
                                            handle=request.handle)
        pid_kind = str(payload.get("pid_kind") or "").strip().casefold()
        if pid_kind and pid_kind not in ORCID_SCHEMES:
            raise ResolverError(
                f"ORCID resolver serves {ORCID_SCHEMES} requests, not "
                f"{pid_kind!r} — refuse loudly, never half-serve")
        known = payload.get("known")
        if not isinstance(known, dict) or not known:
            raise ResolverError(
                "malformed socket-publisher request: expected a non-empty "
                "'known' mapping")
        return self._resolve_from_known(known)

    def _resolve_from_known(self, known: Dict[str, Any],
                            handle: str = "") -> List[Statement]:
        orcid = _known_orcid(known)
        if not orcid and handle and _looks_like_orcid_id(handle):
            orcid = handle
        if orcid:
            return self.resolve(orcid)
        name = _known_name(known)
        if not name and handle:
            name = handle.strip()
        if not name:
            raise ResolverError(
                f"malformed socket-publisher ORCID request: 'known' "
                f"carries neither an ORCID iD nor a name (got keys "
                f"{sorted(known)})")
        affiliation = ""
        for key in ("affiliation", "affiliation_org_name",
                    "organization_name", "organisation_name"):
            value = known.get(key)
            if isinstance(value, str) and value.strip():
                affiliation = value.strip()
                break
        return self.resolve_name(name, affiliation)

    def _http(self) -> Transport:
        if self._transport is None:
            import httpx
            self._transport = httpx.Client(
                timeout=30.0, follow_redirects=True,
                headers={"Accept": "application/json"})
        return self._transport

    def _verify_identifier(self, source: Any, orcid: str) -> None:
        if not self._mapping.identifier_path:
            return
        recorded = _get_path(source, self._mapping.identifier_path)
        recorded = str(recorded).strip() if recorded is not None else ""
        if not recorded:
            raise ResolverError(
                f"{self._mapping.name} record for {orcid} carries no "
                f"persistent identifier at {self._mapping.identifier_path!r}"
                f" — refusing to enrich a person I cannot identify")
        if normalize_orcid(recorded).casefold() != orcid.casefold():
            raise ResolverError(
                f"ORCID mismatch: requested {orcid!r} but the "
                f"{self._mapping.name} record identifies {recorded!r} — "
                f"this knowledge belongs to a different person")

    def _map_affiliation(self,
                         source: Any) -> Optional[Dict[str, Any]]:
        if not self._mapping.affiliation_path:
            return None
        for summary in _iter_path(source, self._mapping.affiliation_path):
            if not isinstance(summary, dict):
                continue
            organization = summary.get("organization")
            if not isinstance(organization, dict):
                continue
            name = str(organization.get("name") or "").strip()
            if not name:
                continue
            mapped: Dict[str, Any] = {"name": name}
            ror_id = self._affiliation_ror(organization)
            if ror_id:
                mapped["identifier"] = {"identifier_value": ror_id,
                                        "identifier_type": "ror"}
            return mapped
        return None

    @staticmethod
    def _affiliation_ror(organization: Dict[str, Any]) -> str:
        disambiguated = organization.get("disambiguated-organization")
        if not isinstance(disambiguated, dict):
            return ""
        identifier = str(disambiguated.get(
            "disambiguated-organization-identifier") or "").strip()
        if not identifier:
            return ""
        source = str(disambiguated.get("disambiguation-source") or "").strip()
        if source.upper() != "ROR" and \
                "ror.org/" not in identifier.casefold():
            return ""
        ror_id = normalize_ror(identifier)
        return ror_id if _ROR_RE.match(ror_id) else ""


# -- ROR ----------------------------------------------------------------------


class RORResolver:
    """Resolves a ROR id (or name) into Organization statements.

    ``method`` selects the ROR → regimo implementation (REF-011 Wave 2):
    ``bespoke`` (the Python mapping table :data:`ROR_MAPPING`, default) or
    ``linkml-map`` (the declarative map under
    ``schema/transformations/ror__to__regimo/`` executed through the shared
    runner with the explicit ``Organization`` class derivation).
    """

    def __init__(self, transport: Optional[Transport] = None,
                 mapping: ServiceMapping = ROR_MAPPING,
                 method: str = "bespoke") -> None:
        if method not in ROR_METHODS:
            raise ResolverError(
                f"unknown ROR resolution method {method!r} — expected one "
                f"of {', '.join(ROR_METHODS)}")
        self._transport = transport
        self._mapping = mapping
        self._method = method

    @property
    def method(self) -> str:
        """The selected ROR transformation method."""
        return self._method

    def resolve(self, ror_id: str) -> List[Statement]:
        """Resolve a direct ROR id into regimo statements."""
        ror_id = normalize_ror(ror_id)
        if not ror_id:
            raise ResolverError("a ROR request needs a ROR id to resolve")
        if not _ROR_RE.match(ror_id):
            raise ResolverError(
                f"not a valid ROR id: {ror_id!r} (expected 0 followed by 8 "
                f"alphanumerics, e.g. 018mejw64)")
        url = self._mapping.api_prefix + ror_id
        source = _fetch_json(self._http(), url, f"ROR record {ror_id}")
        return [self._statement_from_record(source, ror_id)]

    def resolve_name(self, name: str) -> List[Statement]:
        """Resolve an organization name through ROR search (loud on doubt)."""
        name = (name or "").strip()
        if not name:
            raise ResolverError("a ROR name resolution needs a name")
        url = (self._mapping.search_prefix + "?" +
               urllib.parse.urlencode({"query": name}))
        source = _fetch_json(self._http(), url,
                             f"ROR search for {name!r}")
        raw_items = source.get("items")
        if raw_items is None:
            raw_items = []
        if not isinstance(raw_items, list):
            raise ResolverError(
                f"ROR search for {name!r} returned a malformed 'items' "
                f"value")
        candidates = [item for item in raw_items if isinstance(item, dict)]
        if self._mapping.required_types:
            candidates = [item for item in candidates
                          if self._has_required_types(item)]
        if not candidates:
            kind = ("funder " if self._mapping.required_types else "")
            raise ResolverError(
                f"no ROR {kind}match for {name!r} — refusing to fabricate "
                f"an organization")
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
                f"ROR search for {name!r} returned a candidate without a "
                f"valid id ({chosen.get(self._mapping.identifier_path)!r})")
        return [self._statement_from_record(chosen, ror_id)]

    def resolve_payload(self, payload: Dict[str, Any]) -> List[Statement]:
        """Resolve a ROR-only request payload."""
        if not isinstance(payload, dict):
            raise ResolverError(
                f"malformed socket-publisher request: expected a mapping, "
                f"got {type(payload).__name__}")
        if _is_request_form(payload):
            request = _parse_request(payload)
            sought = request.sought.strip().casefold()
            if sought not in ROR_SCHEMES:
                raise ResolverError(
                    f"ROR resolver serves {ROR_SCHEMES} requests, not "
                    f"{request.sought!r} — refuse loudly, never half-serve")
            return self._resolve_from_known(dict(request.known or {}),
                                            handle=request.handle)
        pid_kind = str(payload.get("pid_kind") or "").strip().casefold()
        if pid_kind and pid_kind not in ROR_SCHEMES:
            raise ResolverError(
                f"ROR resolver serves {ROR_SCHEMES} requests, not "
                f"{pid_kind!r} — refuse loudly, never half-serve")
        known = payload.get("known")
        if not isinstance(known, dict) or not known:
            raise ResolverError(
                "malformed socket-publisher request: expected a non-empty "
                "'known' mapping")
        return self._resolve_from_known(known)

    def _resolve_from_known(self, known: Dict[str, Any],
                            handle: str = "") -> List[Statement]:
        ror_id = _known_ror(known)
        if not ror_id and handle and _looks_like_ror_id(handle):
            ror_id = handle
        if ror_id:
            return self.resolve(ror_id)
        name = ""
        for key in ("organization_name", "organisation_name",
                    "publisher_name", "name"):
            value = known.get(key)
            if isinstance(value, str) and value.strip():
                name = value.strip()
                break
        if not name and handle:
            name = handle.strip()
        if not name:
            raise ResolverError(
                f"malformed socket-publisher ROR request: 'known' carries "
                f"neither a ROR id nor an organization name (got keys "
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
                f"refusing to emit an organization without a name")
        content["identifier"] = {
            "identifier_value": ror_id,
            "identifier_type": self._mapping.identifier_type or "ror",
        }
        return Statement(iri=self._mapping.iri_base + ror_id,
                         content=content)

    def _transform_linkml_map(self, source: Any, ror_id: str,
                              class_derivation: str = "Organization") -> Dict[str, Any]:
        """Run the declarative ROR → regimo map through the shared runner.

        The map has two derivations (``Organization`` and ``Funder``) sharing
        ``populated_from: RorRecord``, so the class derivation must be selected
        explicitly. This driver fetches, verifies and wraps the result.
        """
        try:
            from regimo_core.socket import MapRunError, run_transformation
        except ImportError as exc:
            raise ResolverError(
                f"ROR linkml-map transformation unavailable: {exc}") from exc
        try:
            result = run_transformation(ROR_TRANSFORMATION, source,
                                        class_derivation=class_derivation)
        except MapRunError as exc:
            raise ResolverError(
                f"ROR record {ror_id} transformation failed: {exc}") from exc
        if not isinstance(result, dict):
            raise ResolverError(
                f"ROR record {ror_id} transformation returned "
                f"{type(result).__name__} instead of a mapping")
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
                f"refusing to enrich an organization I cannot identify")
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


# -- combined publisher resolver ---------------------------------------------


class PublisherResolver:
    """Routes a socket-publisher payload to ORCID (persons) or ROR (orgs).

    ``orcid_method`` selects the ORCID transformation (``bespoke`` default or
    ``java-class``); ``ror_method`` selects the ROR transformation (``bespoke``
    default or ``linkml-map``).
    """

    def __init__(self, transport: Optional[Transport] = None,
                 orcid: Optional[ORCIDResolver] = None,
                 ror: Optional[RORResolver] = None,
                 orcid_method: str = "bespoke",
                 ror_method: str = "bespoke") -> None:
        self._orcid = orcid if orcid is not None \
            else ORCIDResolver(transport=transport, method=orcid_method)
        self._ror = ror if ror is not None \
            else RORResolver(transport=transport, method=ror_method)

    def resolve_payload(self, payload: Dict[str, Any]) -> List[Statement]:
        if not isinstance(payload, dict):
            raise ResolverError(
                f"malformed socket-publisher request: expected a mapping, "
                f"got {type(payload).__name__}")
        if _is_request_form(payload):
            request = _parse_request(payload)
            sought = request.sought.strip().casefold()
            known = dict(request.known or {})
            if sought in ORCID_SCHEMES:
                return self._orcid._resolve_from_known(
                    known, handle=request.handle)
            if sought in ROR_SCHEMES:
                return self._ror._resolve_from_known(
                    known, handle=request.handle)
            schemes = ORCID_SCHEMES + ROR_SCHEMES
            raise ResolverError(
                f"socket-publisher serves {schemes} requests, not "
                f"{request.sought!r} — refuse loudly, never half-serve")
        pid_kind = str(payload.get("pid_kind") or "").strip().casefold()
        known = payload.get("known")
        if not isinstance(known, dict) or not known:
            raise ResolverError(
                "malformed socket-publisher request: expected a non-empty "
                "'known' mapping")
        if pid_kind in ORCID_SCHEMES:
            return self._orcid._resolve_from_known(known)
        if pid_kind in ROR_SCHEMES:
            return self._ror._resolve_from_known(known)
        if pid_kind:
            schemes = ORCID_SCHEMES + ROR_SCHEMES
            raise ResolverError(
                f"socket-publisher serves {schemes} requests, not "
                f"{pid_kind!r} — refuse loudly, never half-serve")
        if _looks_like_ror_known(known):
            return self._ror._resolve_from_known(known)
        if _looks_like_orcid_known(known) or _looks_like_person(known):
            return self._orcid._resolve_from_known(known)
        raise ResolverError(
            f"malformed socket-publisher request: cannot tell whether a "
            f"person (ORCID) or organization (ROR) is sought from known "
            f"keys {sorted(known)}")


# -- payload helpers ----------------------------------------------------------


def _is_request_form(payload: Dict[str, Any]) -> bool:
    return ("request" in payload or "kind" in payload
            or "notification_id" in payload)


def _parse_request(payload: Dict[str, Any]) -> PIDRequest:
    try:
        return PIDRequest.from_payload(payload)
    except Exception as exc:
        raise ResolverError(f"malformed pid-request payload: {exc}") from exc


def _looks_like_orcid_id(value: str) -> bool:
    return bool(_ORCID_RE.match(normalize_orcid(value)))


def _looks_like_ror_id(value: str) -> bool:
    return bool(_ROR_RE.match(normalize_ror(value)))


def _known_orcid(known: Dict[str, Any]) -> str:
    if not isinstance(known, dict):
        return ""
    for key in ("orcid", "orcid_id"):
        value = known.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    identifier = known.get("identifier")
    if isinstance(identifier, dict) and \
            str(identifier.get("identifier_type") or "").strip().casefold() \
            == "orcid":
        value = identifier.get("identifier_value")
        if isinstance(value, str) and value.strip():
            return value.strip()
    handle = known.get("handle")
    if isinstance(handle, str) and _looks_like_orcid_id(handle):
        return handle.strip()
    return ""


def _known_name(known: Dict[str, Any]) -> str:
    if not isinstance(known, dict):
        return ""
    for key in ("name", "full_name"):
        value = known.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    given = ""
    for key in ("given_names", "given_name"):
        value = known.get(key)
        if isinstance(value, str) and value.strip():
            given = value.strip()
            break
    family = ""
    for key in ("family_name", "family_names"):
        value = known.get(key)
        if isinstance(value, str) and value.strip():
            family = value.strip()
            break
    if given and family:
        return f"{given} {family}"
    return given or family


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


def _looks_like_orcid_known(known: Dict[str, Any]) -> bool:
    return bool(_known_orcid(known))


def _looks_like_person(known: Dict[str, Any]) -> bool:
    if _known_name(known):
        return True
    for key in ("affiliation", "affiliation_org_name",
                "orcid", "orcid_id"):
        value = known.get(key)
        if isinstance(value, str) and value.strip():
            return True
    return False


def _looks_like_ror_known(known: Dict[str, Any]) -> bool:
    if _known_ror(known):
        return True
    for key in ("organization_name", "organisation_name"):
        value = known.get(key)
        if isinstance(value, str) and value.strip():
            return True
    return False
