---
id: Kafka-Messages in der UI sichtbar machen (Databus-Bridge in socket-ux)
type: user-story
epic: "[[CF1]]"
status: done
priority: medium
assignee: "@me"
created: 2026-11-23
due: 17.12.2026
tags:
  - feado/03
  - databus
---

## Business Context
> **As a** Researcher / UI user
> **I want to** see the Kafka databus messages (headers + payloads) of the EDO sockets in a suitable way in the user interface
> **So that** the ontology-aware bus becomes observable — which socket published what, when, with which provenance — without command-line tooling

Revisits [[CF1-001-Databus-broker]] (Databus as a separated Kafka broker, closed 2026-11-18): the bus carries real payloads since then, but the browser cannot speak the Kafka wire protocol. The frontend already ships the display side — `frontend/vue-frontend/src/components/TheDatabus.vue` + `src/lib/databus.ts` (topic chips, 6-header-contract table, expandable messages with headers/payload JSON, demo fallback) — against a REST bridge contract that is explicitly marked **"backend — to be implemented"**. This card implements that backend in **socket-ux** and switches the UI from demo data to the real bus.

---

## Plan — socket-ux side (the `/bus` REST bridge)

1. **Reuse the existing consumer, add a ring buffer.** `events.py::BusSubscriber` already consumes `edo.projects.v1` in a background thread and fans events out through `EventBus` → SSE. Extend it to subscribe to all configured topics and, alongside the SSE fan-out, append every decoded message to a bounded per-topic `collections.deque(maxlen≈100)` enriched with `partition`, `offset` and broker timestamp. Rationale: Kafka has no native tail-N read; per-request consumer seeks are slow and unbounded; the ring buffer also serves topics the consumer already passes through, with no extra client-visible latency.
2. **New module `databus.py`** with endpoints in `api.py` under `/api/v1/bus/…`, matching the exact contract `databus.ts` already calls:
   - `GET /api/v1/bus/topics` — AdminClient `list_topics()` → `[{name, partitions}]`
   - `GET /api/v1/bus/topics/{topic}/messages?limit=N` — last N messages from the ring buffer (headers verbatim per the 6-header contract, payload as decoded JSON)
   - `POST /api/v1/bus/topics/{topic}/messages` — publish via the existing `BusPublisher`, validating the posted header against the ordered 6-key contract (makes the frontend's `publishMaDmp` real)
   - `GET /api/v1/bus/status` — broker reachability, per-topic buffer fill, subscriber state (feeds the "bridge online" chip)
3. **Vite proxy** — add `/bus` → `http://localhost:8090/api/v1/bus` (with rewrite) next to the existing `/ux` proxy, so `bridgeBase()`'s default `/bus` works unchanged and no `databus.ts` URL logic changes.
4. **Graceful degradation unchanged** — without/unreachable broker the endpoints answer `{"online": false}`; `TheDatabus.vue` keeps its demo-message fallback (existing behaviour). No new dependencies (`confluent-kafka` already in the socket stack).
5. **Tests** — socket-ux's established two-tier pattern: fake consumer objects / `httpx.MockTransport`, no broker needed; one `live`-marked test against the real broker.

## Acceptance Criteria
- [x] **Scenario:** Bridge exposes topics and recent messages
	- **Given:** The Kafka broker is running and `KAFKA_BOOTSTRAP_SERVERS` is configured for socket-ux
	- **When:** `GET /api/v1/bus/topics` and `GET /api/v1/bus/topics/{topic}/messages?limit=20` are called
	- **Then:** The topic list matches the broker, and each returned message carries the 6-header contract (socket_id, ontology_uri, project_id, schema_id, timestamp, lineage) plus topic/partition/offset
- [x] **Scenario:** Messages become visible in the UI
	- **Given:** The bridge is online and the frontend opens the Databus view
	- **When:** Messages exist on a topic (e.g. after a sync run publishes `project.created` on `edo.projects.v1`)
	- **Then:** `TheDatabus.vue` shows the real messages (topic chips, expandable header/payload view) instead of the demo message; without broker it stays in demo mode
- [x] **Scenario:** Publishing from the UI works
	- **Given:** The bridge is online
	- **When:** `POST /api/v1/bus/topics/{topic}/messages` receives a payload + 6-header document
	- **Then:** The message is produced to the topic and appears in the topic's recent messages
- [x] **Scenario:** Offline behaviour preserved
	- **Given:** No broker is configured or reachable
	- **When:** The frontend queries the bridge endpoints
	- **Then:** They answer `online: false` (no 500s), the UI keeps the demo fallback, and the rest of socket-ux keeps working

---

## Technical Context & Resources
- **Origin card:** [[CF1-001-Databus-broker]] — Databus as a separated Kafka broker (bus, header contract, round trip closed there).
- **Frontend display (exists):** `frontend/vue-frontend/src/components/TheDatabus.vue`, `frontend/vue-frontend/src/lib/databus.ts` (`BusMessage`/`BusTopic` interfaces, `HEADER_CONTRACT`, `/bus` base URL).
- **Backend socket:** `components/socket-ux` — `src/socket_ux/{events.py,bus.py,api.py,config.py}`; `BusSubscriber` (consumer thread), `EventBus` (SSE fan-out), `BusPublisher` + `MessageHeader` (6-header contract mirror of `regimo_core.interfaces.message`).
- **Broker:** root `docker-compose.yml` Kafka :9092; topic `edo.projects.v1` (regimo-core sync events), `edo.dmp.v1`, `edo.crate.v1`.
- **Proxy precedent:** vue-frontend dev server proxies `/ux` → `http://localhost:8090` (rewrite); the new `/bus` proxy follows the same pattern.
- **Downstream alignment:** the 6-header contract is frozen (`core/README.md` "Header contract invariants") — the bridge displays it verbatim, it never transforms it.

## Activity Log / Notes
- *2026-11-23:* Card created from a revisit of [[CF1-001-Databus-broker]]: the bus carries real payloads since 2026-11-18, but the UI Databus view still runs on demo data because the REST bridge backend does not exist. socket-ux plan (ring buffer + `/api/v1/bus/*` endpoints + Vite proxy) recorded above as the implementation blueprint; frontend display components already exist and are waiting for the bridge.
- *2026-11-23:* **Scope split — search/grouping moved to [[CF2-008-semantic-search]] (CF2 domain).** This card stays the *access* layer (raw inspector: bridge, ring buffer, display of messages as they are). Faceted/semantic search and grouped views are presentation concerns and live in the CF2 card; this card's ring buffer and `/api/v1/bus/*` endpoints are its foundation.
- *2026-11-23:* **Implemented.** `events.py`: the bridge consumer now subscribes to every `edo.*` topic (`KAFKA_TOPIC_PATTERN`, default `^edo\.`), extracts partition/offset/broker-timestamp, and records each decoded message into per-topic ring buffers (`databus.py::DatabusStore`, capacity `BUS_BUFFER_SIZE=100`, de-duplicated by `(topic, partition, offset)`). `api.py`: `GET /api/v1/bus/topics` (AdminClient, internals filtered, **503** when unconfigured/unreachable → frontend demo mode), `GET /api/v1/bus/topics/{topic}/messages` (bare JSON array, as `recentMessages()` expects), `POST …/messages` (validates the 6-header contract → 400; publishes via `BusPublisher` → 503 when no producer), `GET /api/v1/bus/status` (always 200). Vite proxy `/bus` retargeted to `http://localhost:8090` with rewrite `/bus` → `/api/v1/bus`; `databus.ts::DEFAULT_TOPIC` → `edo.projects.v1` (the topic that actually carries traffic). 44 tests (`tests/test_databus.py` new, incl. one live-broker test, opted in via `EDO_LIVE_BUS=1`).
- *2026-11-23:* **Verified against the real broker** (compose stack, socket-ux rebuilt + restarted): `GET /bus/topics` through the Vite dev proxy (`localhost:5173/bus/topics`) lists the `edo.*` topics; `POST` published a message to `edo.dmp.v1` and the consumer recorded it within ~2 s with header verbatim + `partition: 0, offset: 1`; `auto.offset.reset` switched to `earliest` so a first assignment backfills the buffer with a topic's recent history (10 crate messages backfilled live). Publishing is *not* recorded locally by the POST endpoint — the consumer records the produced message once, with its partition/offset (avoids duplicates). Caveat: the buffer holds what flowed since the consumer first assigned the topic (committed offsets skip older history on restart) — recent-messages semantics, as planned.
- *2026-11-23:* Deployed via the compose stack (`docker compose up -d --build socket-ux`); frontend copy updated (bridge is no longer "to be implemented"). Visual check of `TheDatabus.vue` at `localhost:5173` still to be done by hand — the data path is verified end to end through the dev proxy.
- *2026-11-23:* **Live tracker.** New SSE endpoint `GET /api/v1/bus/events` streams every bus message in full (topic, payload, header, partition, offset, broker timestamp) as `event: bus.message` — the consumer already fans every Kafka record through the in-process `EventBus`, so no extra subscription. `databus.ts::subscribeLive()` wraps it in an `EventSource` (auto-reconnect); `TheDatabus.vue` connects when the bridge is online and shows a pulsing "live · N · HH:MM:SS" chip (click to pause/resume): new messages are prepended to the selected topic's view live (de-duplicated by `(topic, partition, offset)`), and the "last sync" chip updates the moment a `sync.round` heartbeat flows. Verified live: `sync.round` heartbeats and a POSTed smoke message appeared on the SSE feed within ~1 s, direct and through the Vite proxy. Caveat (Kafka, as before): a message on a topic the consumer has not yet been assigned (brand-new topic, up to the metadata-refresh interval) reaches the tracker only after that rebalance.
- *2026-11-23:* **Deviation from AC 4 — demo fallback removed.** The card originally planned to keep the Databus demo-message fallback when the bridge is offline ("the UI keeps the demo fallback"). During the Weatherstation-removal cleanup ([[CF1-013-graceful-empty-states]]) the demo fallback was deliberately dropped: the UI now shows an offline hint ("Bridge offline") instead of fake data, per the no-demo-data policy. The offline-behaviour guarantee itself still holds (no 500s, rest of socket-ux keeps working).
- *2026-11-23:* **Bus drawer.** New `TheBusDrawer.vue`: a right-side app drawer (broadcast icon in the app bar, all modes) showing the Kafka messages compactly — backfills the recent messages of every `edo.*` topic from the CF1-012 bridge ring buffers, merged newest-first, then appends live deliveries from the SSE tracker (pulsing "live · N" chip). Rows expand to the full 6-header + payload JSON; bridge offline shows the no-demo-data hint ([[CF1-013-graceful-empty-states]]). The SSE subscription is opened only while the drawer is open; the full inspector (topics, header contract, publish) stays in the debug-mode Databus view. Refined after first use: the Bus button sits at the right end of the app-bar nav, and the drawer is **pinnable** (pin icon in its header, persisted as `busPinned` in the settings store) — pinned it becomes a permanent right drawer that pushes the content and stays open across reloads; unpinned it is a temporary overlay.
- *2026-11-23:* **Icons were invisible app-wide — root cause found via the missing broadcast icon.** The app never loaded an MDI icon font (no `@mdi/font` in `node_modules`, no CSS import anywhere) while Vuetify's default icon set is the font-based `mdi` — every `v-icon` (app-bar nav icon, sync icons, chips, the new broadcast button) rendered as empty space. Fixed without a new dependency by switching `main.ts` to Vuetify's bundled SVG set (`vuetify/iconsets/mdi-svg`, `defaultSet: 'mdi'`); all icons now render, including the app-bar broadcast button.
- *2026-11-23:* **Extended — sync process becomes observable.** The UI previously only saw *changes* (`project.created/updated/removed`), never the state of the sync itself. `regimo-core` now publishes one heartbeat per round on the new topic `edo.sync.v1` (`core/src/regimo_core/sync/events.py::publish_round_event`: stats created/updated/removed/skipped, per-project skip reasons, duration_ms; `engine.py::run_once` emits it every round, even idle ones — a quiet bus then still proves the engine is alive). `TheDatabus.vue`: "last sync" chip (round stats, warning-coloured when projects were skipped), clickable topic chips with a message-area hint for empty topics. Verified live: two `regimo-core sync -v` rounds appeared in the buffer (through the Vite proxy) with correct stats and duration; consumer picked the new topic up after its first rebalance.
