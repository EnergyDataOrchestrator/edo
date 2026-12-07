"""socket-ux FastAPI application.

The API the vue-frontend talks to:

* ``GET /healthz``                     — liveness (+ internal-DB reachability)
* ``GET /api/v1/projects``             — projects and their key values (Fuseki)
* ``GET /api/v1/facade/records``       — browse the published Records (AMT1)
* ``GET /api/v1/facade/records/{rid}`` — Record detail: Statements + provenance (AMT2)
* ``GET /api/v1/questionary/variants`` — pigeon Catalog variants (AMT3 Step 1, fellow+)
* ``GET /api/v1/transformations``      — Transformation specifications (AMT3 Step 6, fellow+)
* ``GET /api/v1/projects/{pid}/values`` — full internal-format document
* ``GET /api/v1/projects/{pid}/crate``  — RO-Crate metadata for NovaCrate
  (both answer with an ``ETag``/``X-Revision-Token`` revision token, UPL-001)
* ``GET /api/v1/events``               — SSE stream of databus project events
* ``GET /api/v1/whoami``               — the RBAC role this instance serves under (EDO_ROLE)
* ``GET /api/v1/bus/…``                — databus REST bridge / live tracker (steward+,
                                         POST publish admin) — card UPL-002

``pid`` is the URL-encoded project IRI from the internal database.

OCC (UPL-001): ``GET .../crate`` serves the *committed* crate from the named
Fuseki graph ``urn:edo:crate:<pid>`` (falling back to the derived crate when
nothing was committed yet); ``PUT .../crate`` persists a crate edit under
``If-Match`` optimistic concurrency (``428`` without the header, ``409`` with
a full conflict payload on stale tokens, card UPL-001 step 3).
"""

from __future__ import annotations

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

from . import crate as crate_mod
from . import crate_store
from . import fuseki
from . import auth
from .bus import CRATE_TOPIC, SOCKET_ID, BusPublisher, MessageHeader, ORDERED_HEADER_KEYS, ontology_uri_from_path
from .config import get_settings
from .databus import DatabusStore, broker_online, list_topics
from .events import BusEvent, EventBus, subscriber_from_settings
from .internal_format import project_doc
from .occ import TokenStore, diff_documents

if TYPE_CHECKING:  # httpx is imported lazily at the Fuseki call sites
    import httpx

logger = logging.getLogger(__name__)

app = FastAPI(title="socket-ux", version="0.1.0", description=(
    "Ontology-aware socket presenting the API for the EDO front end."
))

_publisher: BusPublisher | None = None
_broker = EventBus()
_subscriber = None  # BusSubscriber | None, started in the lifespan below
_databus = DatabusStore()  # per-topic ring buffers behind the /bus bridge
_token_store: TokenStore | None = None  # OCC revision tokens (UPL-001)


def token_store() -> TokenStore:
    """The OCC token store (file-backed when SOCKET_UX_OCC_STATE_FILE is set)."""
    global _token_store
    if _token_store is None:
        _token_store = TokenStore(get_settings().occ_state_file)
    return _token_store


def broker() -> EventBus:
    """The in-process event broker feeding the SSE endpoint."""
    return _broker


@asynccontextmanager
async def _lifespan(_: FastAPI):
    global _subscriber
    settings = get_settings()
    # Fail fast on a misconfigured EDO_ROLE (UPL-002) instead of serving
    # everything under a silently mis-parsed role.
    auth.instance_role(settings)
    _broker.attach_loop(asyncio.get_running_loop())
    _subscriber = subscriber_from_settings(
        _broker, settings.kafka_bootstrap_servers,
        store=_databus, pattern=settings.kafka_topic_pattern)
    if _subscriber is not None:
        _subscriber.start()
    try:
        yield
    finally:
        if _subscriber is not None:
            _subscriber.stop()
            _subscriber = None


app.router.lifespan_context = _lifespan


def publisher() -> BusPublisher:
    global _publisher
    if _publisher is None:
        settings = get_settings()
        _publisher = BusPublisher(
            settings.kafka_bootstrap_servers,
            ontology_uri_from_path(settings.ontology_path),
        )
    return _publisher


@app.get("/healthz")
def healthz() -> dict[str, Any]:
    settings = get_settings()
    try:
        with _client(settings) as client:
            client.get(settings.fuseki_url, timeout=3.0)
        fuseki_ok = True
    except Exception:
        fuseki_ok = False
    return {"status": "ok", "fuseki": "up" if fuseki_ok else "unreachable"}


# -- RBAC (UPL-002, option B): per-instance role + capability enforcement -----


@app.get("/api/v1/whoami")
def whoami() -> dict[str, Any]:
    """The role this instance serves under, for the frontends' role display.

    The UI may only *narrow* its locally chosen role against this value — the
    instance role is the ceiling. Mutating endpoints answer
    ``403 {required_role, ...}`` per the card's server-side-mirror invariant.
    """
    settings = get_settings()
    role = auth.instance_role(settings)
    return {
        "role": role,
        "source": "EDO_ROLE",
        "capabilities": auth.capabilities_for(role),
    }


def _client(settings) -> "httpx.Client":
    import httpx

    return httpx.Client(base_url=settings.fuseki_url)


@app.get("/api/v1/ontology/terms")
def ontology_terms(q: str, limit: int = 20) -> dict[str, Any]:
    """Ranked ontology-term candidates for a free-text query (UPL-004 Stage 3).

    The search runs over the labels the internal graph actually carries
    (rdfs:label, skos:prefLabel/altLabel, dcterms:title) — an empty match is
    returned honestly as an empty list, never as invented terms. Read-only,
    available to every role like ``/api/v1/projects``.
    """
    import httpx

    from . import ontology

    settings = get_settings()
    try:
        with httpx.Client(timeout=10.0) as client:
            terms = ontology.search_terms(settings, client, q, limit)
    except ontology.OntologyError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return {"query": q, "terms": terms}


@app.post("/api/v1/cca/recommendations")
def cca_recommendations(body: dict[str, Any]) -> dict[str, Any]:
    """Term candidates per CSV column — the CCA recommendation batch endpoint.

    Body: ``{"columns": [{"name": str, "sample_values": [str, …]}, …],
    "limit": int}``. The response carries per column the ranked candidates
    from the graph-backed search (strategies: full name, name tokens, first
    sample value); candidates may legitimately be empty.
    """
    import httpx

    from . import ontology

    columns = body.get("columns") if isinstance(body, dict) else None
    if not isinstance(columns, list) or not all(isinstance(c, dict) for c in columns):
        raise HTTPException(status_code=400, detail={
            "code": "invalid_body",
            "message": 'expected {"columns": [{"name": …, "sample_values": […]}, …]}',
        })
    limit = body.get("limit", 5) if isinstance(body, dict) else 5
    if not isinstance(limit, int) or isinstance(limit, bool) or not (1 <= limit <= 50):
        raise HTTPException(status_code=400, detail={
            "code": "invalid_body", "message": "limit must be an integer in [1, 50]",
        })

    settings = get_settings()
    try:
        with httpx.Client(timeout=30.0) as client:
            recommendations = ontology.recommend_for_columns(settings, client, columns, limit)
    except ontology.OntologyError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return {"recommendations": recommendations}


@app.get("/api/v1/projects")
def projects() -> dict[str, Any]:
    """Projects and their values from the internal database."""
    import httpx

    settings = get_settings()
    try:
        with httpx.Client(timeout=10.0) as client:
            found = fuseki.list_projects(settings, client)
    except fuseki.FusekiError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return {"projects": found}


# -- Facade (AMT1 BrowseFacade / AMT2 ViewRecordDetail) -----------------------
# The Facade is the read-only projection over the published Records. A Record
# is a Statement that is persisted; every ``edo:Project`` in the internal
# graph is one. Browsing is open to every role (``browseFacade``: guest).


@app.get("/api/v1/facade/records")
def facade_records(
    q: str = "",
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    sort: str = Query(default="title", pattern="^-?title$"),
) -> dict[str, Any]:
    """Browse the published Records (AMT1) — search, paginate, sort by title.

    Returns ``{"records": [...], "total", "limit", "offset"}``. Only fields
    the internal graph holds are reported; an empty match is an honest empty
    list (no fabricated facets, CF1-013).
    """
    import httpx

    from . import facade as facade_mod

    settings = get_settings()
    try:
        with httpx.Client(timeout=15.0) as client:
            return facade_mod.list_records(settings, client, q=q, limit=limit,
                                           offset=offset, sort=sort)
    except facade_mod.FacadeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.get("/api/v1/facade/records/{record_id:path}")
def facade_record_detail(record_id: str) -> dict[str, Any]:
    """Record detail (AMT2): summary + Statements + best-effort bus provenance.

    ``record_id`` is the URL-encoded Record IRI. The Statements are the
    per-node ``predicate → object`` groups of the Record's internal-format
    graph (``Metadata`` tab); the provenance lists the bus messages that
    carried this Record's IRI recently (ring-buffer window — best effort, an
    empty list is honest, not an error).
    """
    import urllib.parse

    import httpx

    from . import facade as facade_mod

    settings = get_settings()
    record_iri = urllib.parse.unquote(record_id)
    try:
        with httpx.Client(timeout=30.0) as client:
            detail = facade_mod.record_detail(settings, client, record_iri)
    except KeyError:
        raise HTTPException(status_code=404, detail={
            "code": "record_not_found", "record": record_iri,
        }) from None
    except (facade_mod.FacadeError, fuseki.FusekiError) as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    detail["provenance"] = _record_provenance(record_iri)
    return detail


def _record_provenance(record_iri: str, limit: int = 20) -> list[dict[str, Any]]:
    """Bus messages recently carrying the Record IRI (ring-buffer window).

    Best effort by design: the buffers only hold the last ``BUS_BUFFER_SIZE``
    messages per topic, and the module is best-effort even offline.
    """
    hits: list[dict[str, Any]] = []
    for topic in sorted(_databus.counts()):
        for message in _databus.recent(topic, limit=100):
            text = json.dumps(message.payload, default=str) if not isinstance(
                message.payload, str) else message.payload
            if record_iri in text or record_iri in json.dumps(message.header, default=str):
                hits.append({
                    "topic": message.topic,
                    "header": message.header,
                    "timestamp": message.timestamp,
                })
                if len(hits) >= limit:
                    return hits
    return hits


# -- Questionary Wizard (AMT3) — Step 1 SelectVariant + Step 6 Emission -------
# Steps 2–5 (answering a Catalog in the running RDMO instance) stay in the
# rdmo-steward context; the wizard shows the delegation honestly instead of
# faking RDMO capture screens.


@app.get("/api/v1/questionary/variants")
def questionary_variants() -> dict[str, Any]:
    """The pigeon Catalog variants (AMT3 Step 1), read from the schema tree.

    One entry per variant under ``schema/source_models/pigeon/variants/``:
    key, English Catalog title, section/question counts. Requires the
    ``captureQuestionary`` capability (fellow+).
    """
    from . import questionary as questionary_mod

    auth.require_capability("captureQuestionary", get_settings())
    variants = questionary_mod.list_variants(Path(get_settings().schema_dir))
    return {"variants": variants}


@app.get("/api/v1/transformations")
def transformations() -> dict[str, Any]:
    """The registered Transformations (AMT3 Step 6), read from the schema tree.

    Every ``schema/transformations/<source>__to__<target>/`` directory with its
    linkml-map specification: id, title, source/target schema, class-mapping
    count. Read-only — the wizard's Socket + Emit-map selector.
    """
    from . import transformations as transformations_mod

    auth.require_capability("captureQuestionary", get_settings())
    specs = transformations_mod.list_transformations(Path(get_settings().schema_dir))
    return {"transformations": specs}


def _etag_response(content: Any, token: str, extra: dict[str, str] | None = None) -> JSONResponse:
    """JSON response carrying the slice's revision token (UPL-001).

    The token travels as ``ETag`` (strong validator, quoted per RFC 7232) and
    as ``X-Revision-Token`` (unquoted, trivial to read in the browser). The
    served bodies stay untouched — NovaCrate and the JSON tree must not see
    transport metadata.
    """
    headers = {"ETag": f'"{token}"', "X-Revision-Token": token}
    if extra:
        headers.update(extra)
    return JSONResponse(content=content, headers=headers)


@app.get("/api/v1/projects/{pid:path}/values")
def project_values(pid: str) -> JSONResponse:
    """Full internal-format document (compact JSON-LD) of one project."""
    import httpx

    settings = get_settings()
    try:
        with httpx.Client(timeout=15.0) as client:
            graph = fuseki.project_graph_jsonld(settings, pid, client)
            doc = project_doc(graph, pid)
    except fuseki.FusekiError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    token = token_store().observe(f"adp:values:{pid}", doc)
    return _etag_response(doc, str(token))


@app.get("/api/v1/projects/{pid:path}/crate")
def project_crate(pid: str) -> JSONResponse:
    """RO-Crate metadata JSON for one project, ready for NovaCrate.

    Serves the committed crate (named Fuseki graph, UPL-001 decision (a))
    when one exists, else the crate derived from the project graph.
    """
    import httpx

    settings = get_settings()
    try:
        with httpx.Client(timeout=15.0) as client:
            graph = fuseki.project_graph_jsonld(settings, pid, client)
            doc = project_doc(graph, pid)
            committed = crate_store.load_committed(settings, pid, client)
    except fuseki.FusekiError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    crate = crate_mod.build_crate(doc, pid)
    derived = crate_mod.crate_metadata_json(crate)
    metadata = committed if committed is not None else derived
    source = "committed" if committed is not None else "derived"
    # Digests live on the verbatim crate document (see crate_store): what a
    # client commits is byte-identical to what GET serves.
    token = token_store().observe(f"fep:crate:{pid}", metadata)

    _broker.publish(BusEvent(
        topic="local.crate.v1",
        payload={"event": "crate.served", "project": pid},
        headers={"socket_id": SOCKET_ID},
    ))
    publisher().publish(
        CRATE_TOPIC,
        {"event": "crate.served", "project": pid,
         "crate_source": source,
         "crate_root": metadata.get("@graph", [{}])[0].get("@id", "./")},
        MessageHeader(
            socket_id=SOCKET_ID,
            project_id=pid,
            schema_id="ro-crate-1.1",
            ontology_uri=ontology_uri_from_path(settings.ontology_path),
            lineage=f"fuseki/{settings.fuseki_dataset} -> socket-ux -> nova-crate",
        ),
    )
    return _etag_response(metadata, str(token), extra={"X-Crate-Source": source})


@app.put("/api/v1/projects/{pid:path}/crate")
def project_crate_put(pid: str, request: Request, body: dict[str, Any]) -> JSONResponse:
    """Commit a crate edit under optimistic concurrency (UPL-001 steps 2b/3).

    ``If-Match`` must carry the current revision token of ``fep:crate:<pid>``:
    missing → ``428``, stale → ``409`` with ``{code, current_revision_token,
    current_digest_sha256, updated_by, updated_at, server_record,
    field_conflicts}`` and *no* partial write. On match the crate is stored in
    the named Fuseki graph ``urn:edo:crate:<pid>`` and announced on
    ``edo.crate.v1`` (``crate.committed``) + SSE.
    """
    import httpx

    settings = get_settings()
    auth.require_capability("editCrate", settings)
    if_match = request.headers.get("if-match", "").strip().strip('"')
    if not if_match:
        raise HTTPException(status_code=428, detail={
            "code": "precondition_required",
            "message": "If-Match with the current revision token is required "
                       "(GET .../crate first)",
        })
    if not isinstance(body, dict) or not body.get("@graph"):
        raise HTTPException(status_code=400, detail={
            "code": "invalid_crate", "message": "body must be ro-crate-metadata.json JSON-LD with an @graph",
        })

    scope = f"fep:crate:{pid}"
    actor = request.headers.get("x-socket-id", "") or "unknown-client"
    try:
        with httpx.Client(timeout=15.0) as client:
            graph = fuseki.project_graph_jsonld(settings, pid, client)
            doc = project_doc(graph, pid)
            committed = crate_store.load_committed(settings, pid, client)
    except fuseki.FusekiError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    derived = crate_mod.crate_metadata_json(crate_mod.build_crate(doc, pid))
    current_metadata = committed if committed is not None else derived
    # Make the store reflect the current state (no-op when unchanged) so the
    # If-Match check compares against what GET would have served. Digests are
    # over the verbatim crate document (see crate_store), so commit and GET
    # observe the same representation.
    token_store().observe(scope, current_metadata)
    new_token, conflict = token_store().commit(scope, body, if_match, actor=actor)
    if conflict is not None:
        raise HTTPException(status_code=409, detail={
            **conflict,
            "code": "revision_conflict",
            "server_record": current_metadata,
            "field_conflicts": diff_documents(body, current_metadata),
        })

    try:
        with httpx.Client(timeout=15.0) as client:
            crate_store.save_committed(settings, pid, body, client)
    except fuseki.FusekiError as exc:
        token_store().observe(scope, current_metadata, actor=actor)
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    payload = {
        "committed": True,
        "event": "crate.committed",
        "project": pid,
        "revision_token": str(new_token),
        "digest_sha256": new_token.digest,
        "updated_by": actor,
    }
    _broker.publish(BusEvent(
        topic="local.crate.v1",
        payload=payload,
        headers={"socket_id": SOCKET_ID},
    ))
    publisher().publish(
        CRATE_TOPIC,
        payload,
        MessageHeader(
            socket_id=SOCKET_ID,
            project_id=pid,
            schema_id="ro-crate-1.1",
            ontology_uri=ontology_uri_from_path(settings.ontology_path),
            lineage=f"socket-ux crate commit -> fuseki/{settings.fuseki_dataset}#{crate_store.crate_graph_uri(pid)}",
        ),
    )
    return _etag_response(payload, str(new_token))


# -- server-sent events (CF1): project changes reach the front end live ------

SSE_KEEPALIVE_S = 15.0


def format_sse(event: BusEvent) -> str:
    """One bus event as an SSE message.

    Project events from regimo-core become ``event: projects-changed`` (the
    front end refetches the list); anything else keeps its action as the
    event name.
    """
    action = event.action or "bus.message"
    data = json.dumps(event.payload, ensure_ascii=False)
    name = "projects-changed" if action.startswith("project.") else action
    return f"event: {name}\ndata: {data}\n\n"


def format_bus_sse(event: BusEvent) -> str:
    """One bus message in full as an SSE message for the live tracker.

    Unlike :func:`format_sse` (which carries only the payload), this ships the
    complete bridge message shape — topic, payload, header, partition, offset,
    broker timestamp — so the Databus view can insert it into the right topic
    view without a round trip.
    """
    data = json.dumps({
        "topic": event.topic,
        "payload": event.payload,
        "header": event.headers,
        "partition": event.partition,
        "offset": event.offset,
        "timestamp": event.timestamp,
    }, ensure_ascii=False)
    return f"event: bus.message\ndata: {data}\n\n"


@app.get("/api/v1/events")
async def events(request: Request) -> StreamingResponse:
    """SSE stream of databus events (``edo.projects.v1`` via regimo-core).

    Emits ``event: projects-changed`` with the event payload as JSON data so
    the front end can refetch the project list; a keep-alive comment keeps
    proxies from closing idle connections.
    """

    async def stream():
        queue = _broker.subscribe()
        try:
            yield "retry: 3000\n\n"
            while True:
                if await request.is_disconnected():
                    break
                try:
                    event = await asyncio.wait_for(
                        queue.get(), timeout=SSE_KEEPALIVE_S)
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
                    continue
                yield format_sse(event)
        finally:
            _broker.unsubscribe(queue)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# -- live tracker feed (CF1-012): every bus message, in full, as SSE ---------


@app.get("/api/v1/bus/events")
async def bus_events(request: Request) -> StreamingResponse:
    """SSE stream of *every* bus message — the Databus view's live tracker.

    Each message is emitted as ``event: bus.message`` with the complete bridge
    shape (topic, payload, header, partition, offset, broker timestamp), so
    the front end can append it live to the selected topic's view. The same
    keep-alive/retry conventions as ``/api/v1/events`` apply. Diagnostics —
    gated to ``viewDiagnostics`` (steward+) like the bus bridge.
    """
    auth.require_capability("viewDiagnostics", get_settings())

    async def stream():
        queue = _broker.subscribe()
        try:
            yield "retry: 3000\n\n"
            while True:
                if await request.is_disconnected():
                    break
                try:
                    event = await asyncio.wait_for(
                        queue.get(), timeout=SSE_KEEPALIVE_S)
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
                    continue
                yield format_bus_sse(event)
        finally:
            _broker.unsubscribe(queue)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# -- databus REST bridge (CF1-012): the bus, as plain REST -------------------
#
# The contract of ``frontend/vue-frontend/src/lib/databus.ts``: topics,
# per-topic recent messages (bare JSON array), publishing with the 6-header
# contract, and a status probe for the "bridge online" chip. Without a
# configured/reachable broker the listing endpoints answer 503 so the
# frontend's ``bridgeAvailable()`` falls back to demo mode.


def _broker_servers() -> str:
    return get_settings().kafka_bootstrap_servers


@app.get("/api/v1/bus/topics")
def bus_topics() -> dict[str, Any]:
    """Topics of the broker as ``{"topics": [{name, partitions}]}``."""
    auth.require_capability("viewDiagnostics", get_settings())
    servers = _broker_servers()
    if not servers:
        raise HTTPException(status_code=503, detail="no databus configured (KAFKA_BOOTSTRAP_SERVERS unset)")
    try:
        topics = list_topics(servers)
    except Exception as exc:  # noqa: BLE001 — offline must answer 503, not 500
        raise HTTPException(status_code=503, detail=f"broker unreachable: {exc}") from exc
    return {"topics": topics}


@app.get("/api/v1/bus/topics/{topic}/messages")
def bus_messages(topic: str, limit: int = Query(default=20, ge=1, le=100)) -> list[dict[str, Any]]:
    """The last ``limit`` messages of one topic from the ring buffer.

    Bare JSON array — that is what ``recentMessages()`` in ``databus.ts``
    expects. Headers are shown verbatim per the 6-header contract.
    """
    auth.require_capability("viewDiagnostics", get_settings())
    return [m.as_api() for m in _databus.recent(topic, limit)]


class BusPublishBody(BaseModel):
    """POST body of the publish endpoint: ``{payload, header}``."""

    payload: dict[str, Any]
    header: dict[str, str]


@app.post("/api/v1/bus/topics/{topic}/messages")
def bus_publish(topic: str, body: BusPublishBody) -> dict[str, Any]:
    """Publish a payload with the 6-header contract to one topic.

    Makes the frontend's ``publishMaDmp()`` real. The message is also
    recorded in the ring buffer right away so it shows up in the topic's
    recent messages without waiting for the consumer round trip (the store
    de-duplicates the consumer's own copy).
    """
    auth.require_capability("manageSystem", get_settings())
    missing = [key for key in ORDERED_HEADER_KEYS if key not in body.header]
    if missing:
        raise HTTPException(
            status_code=400,
            detail="header violates the 6-header contract; missing: " + ", ".join(missing))
    header = MessageHeader(
        socket_id=body.header.get("socket_id", ""),
        ontology_uri=body.header.get("ontology_uri", ""),
        project_id=body.header.get("project_id", ""),
        schema_id=body.header.get("schema_id", ""),
        timestamp=body.header.get("timestamp", ""),
        lineage=body.header.get("lineage", ""),
    )
    if not publisher().publish(topic, body.payload, header):
        raise HTTPException(status_code=503, detail="bus publishing unavailable (no producer/broker)")
    # No local record here: the bridge consumer picks the produced message up
    # within ~1 s and records it once (with partition/offset) — recording it
    # locally too would show it twice.
    return {"published": True, "topic": topic}


@app.get("/api/v1/bus/status")
def bus_status() -> dict[str, Any]:
    """Bridge status: broker reachability, subscriber, per-topic buffer fill.

    Diagnostics — gated to ``viewDiagnostics`` (steward+) like the bus bridge.
    """
    auth.require_capability("viewDiagnostics", get_settings())
    servers = _broker_servers()
    return {
        "online": broker_online(servers),
        "subscriber": _subscriber is not None,
        "buffered": _databus.counts(),
    }
