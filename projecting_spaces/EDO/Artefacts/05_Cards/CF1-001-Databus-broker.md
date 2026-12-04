---
id: Implement the [[Databus]] as a separated Kafka-Broker
type: user-story
epic: "[[CF1]]"
status: done
priority: high
assignee: "@me"
created: 2026-11-18
due: 27.11.2026
tags:
  - priority/victory
  - feado/03
---

## Business Context
> **As a** Researcher / socket
> **I want to** Publish machine-actionable metadata (the maDMP document) as the first payload onto a shared, ontology-aware bus
> **So that** downstream sockets can consume DMP metadata with standardised headers and schema-based (de)serialisation

---

## Acceptance Criteria
- [x] **Scenario:** Kafka bus is up via docker-compose
	- **Given:** Docker + docker-compose are available on the host
	- **When:** `docker compose up -d zookeeper kafka` is run
	- **Then:** Zookeeper (2181) and Kafka (9092) report healthy and start cleanly
- [x] **Scenario:** DMP topic is created
	- **Given:** The bus is running
	- **When:** The topic is provisioned (explicitly or auto-created on first produce)
	- **Then:** Topic `edo.dmp.v1` exists (3 partitions, matching `num.partitions=3`)
- [x] **Scenario:** Message header/metadata contract defined
	- **Given:** `regimo-core` is the shared bus library
	- **When:** `core/interfaces/message.py` is created
	- **Then:** It defines the ontology-aware header metadata (socket_id, ontology_uri, project_id, schema_id, timestamp, lineage) and a helper to build headers from a maDMP payload
- [x] **Scenario:** JSON bus client with produce/consume
	- **Given:** `regimo-core` provides shared bus logic
	- **When:** `core/lib/bus.py` is created
	- **Then:** It exposes a JSON `BusClient` (producer/consumer) that enforces the header contract plus a `publish_maDMP(path)` convenience that publishes `{"dmp": ...}` to `edo.dmp.v1`
- [x] **Scenario:** maDMP round-trip on the bus
	- **Given:** The bus is running and the payload file exists
	- **When:** `Measurement_02.render.json` is produced to `edo.dmp.v1` and consumed back
	- **Then:** The returned JSON parses, keys are present, emits the maDMP first payload intact

---

## Technical Context & Resources
- **Fragment:** [[03_Databus]]
- **Orchestrator:** edo umbrella (Kafka + Zookeeper via docker-compose)
- **Infrastructure:** `docker-compose.yml` (`confluentinc/cp-zookeeper:7.5.0`, `confluentinc/cp-kafka:7.5.0`, host `9092:9092`) + `infrastructure/config/{zookeeper,server}.properties` (7-day/10GB retention, `auto.create.topics.enable=true`, `num.partitions=3`)
- **Bus library:** `core/` (submodule `regimo-core`) — planned `interfaces/` (Kafka header/metadata contract) + `lib/` (shared producer/consumer patterns). Successor adapter from **CF1-004**: the maDMP exporter is the first publisher.
- **Payload (first message):** `projecting_spaces/EDO/Artefacts/07_Fragments/scripts/dmp/measurement_02/Measurement_02.render.json` (contains `{"dmp": {...}}`, produced & verified in **CF1-004**)
- **Producer (provenance):** `components/socket-rdmo/madmp-exporter/` — the RDMO maDMP export plugin that produced the payload; its rendered document is what gets published.
- **Python tooling:** root `pyproject.toml` / `uv.lock` (`uv sync`). No Kafka client dependency yet — to be added (`confluent-kafka>=2.x` for the cp images, or `kafka-python` for pure-python dev round-trip); the RDMO instance python is `/Users/ot2661/Servers/rdmo-app/env/bin/python`.
- **Schema:** maDMP is validated against the LinkML `madmp-lightmodel.yaml`; the bus schema_id header should pin the schema/ontology the message conforms to.

## Activity Log / Notes
- *2026-11-18:* Card created for the Databus. Previously the file held an unrelated auth/token-rotation template (stale business context, ACs, tech context, activity log from 2026-06-10); fully rewritten for the Databus with the maDMP document as first payload. Kanban already referenced `[[CF1-001-Databus-broker]]` correctly (due 2026-11-27) — no kanban edit needed. Settings JSON untouched.
- *2026-11-18:* **regimo-core module scaffolded** (`core/` submodule): src-layout package with `confluent-kafka>=2.5` (uv sync → `core/.venv`), plus `interfaces/message.py` (the 6-header `MessageHeader` contract with Kafka-bytes (de)serialisation) and `lib/bus.py` (JSON `BusClient` with produce/consume, `publish_maDMP`, `BusError`). Root `edo` `pyproject.toml` gained `regimo-core` via `[tool.uv.sources] regimo-core = { path = "core" }`; `uv sync` at root installs it into `.venv`.
- *2026-11-18:* **Bus brought up + first-payload round trip complete.** Fixed two real bus bugs uncovered by the host round trip: (1) `infrastructure/config/server.properties` advertised only `PLAINTEXT://kafka:9092`, which a host client can't resolve — reworked to the Confluent internal+external two-listener setup (`PLAINTEXT://:29092` + `PLAINTEXT_HOST://:9092`, `advertised.listeners`= `kafka:29092` + `localhost:9092`, `inter.broker.listener.name=PLAINTEXT`) and removed the now-redundant `KAFKA_ADVERTISED_LISTENERS`/`KAFKA_LISTENER_SECURITY_PROTOCOL_MAP` env from `docker-compose.yml` (the mounted properties file is the single source of truth); (2) single-broker cluster failed to start the group coordinator (`COORDINATOR_NOT_AVAILABLE`) because the internal `__consumer_offsets` topic defaults to replication-factor 3 — set `offsets.topic.replication.factor=1`. Round-trip script `components/utils/lib/kafka/roundtrip_madmp.py` published `Measurement_02.render.json` (`{"dmp": ...}`) to `edo.dmp.v1` and consumed it back: **ROUND-TRIP OK** — payload intact, all six headers correct (`socket-rdmo`, regimo-ontology URI, project 4, `madmp-lightmodel`, timestamp, lineage). All 5 ACs ticked.
- *2026-11-18:* **Card closed — moved to ✅ Done.** `regimo-core` test suite fleshed out under `core/tests/` (two-tier: deterministic unit tests + a `@pytest.mark.live` round-trip that auto-skips without a broker; 19 passed incl. live) and the project's testing workflow documented in `core/README.md` under *Modus Operandi*. Cleaned up `lib/bus.py` diagnostics (unused `Callable` import; rewritten `poll()` to be type-checker-clean and robust against tombstones). Card moved to **✅ Done** on the kanban (done::2026-11-18).
