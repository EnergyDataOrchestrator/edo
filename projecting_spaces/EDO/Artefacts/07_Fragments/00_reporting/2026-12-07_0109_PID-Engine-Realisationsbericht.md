# Bericht: Die PID-Maschine als stehender Verbund — Realisationsstand

**Erstellt:** 2026-12-07, 01:09
**Basis:** Berichtsreihe `00_reporting`; Fortsetzung von
`2026-12-07_0008_Machbarkeitsstudie-Realisationsstand.md` (Abschnitt „Was die
Studie NICHT vorsah, aber inzwischen existiert" — Ereignisarchitektur) und der
Sprint-Arbeit zu CF1-013 (PID-Anreicherung)
**Berichtsumfang:** Der Weg vom einmaligen, manuellen PIDINST-CLI-Durchlauf zum
**stehenden Engine-Verbund in docker-compose** (ein Container pro Socket,
Trigger-Poll alle 24 s) inkl. Live-Runde für RDMO-Projekt 16,
Katalog-Auffrischung auf der laufenden RDMO-Instanz und Commit-Lage
(Stand: HEAD `bd7a4de` / core `2a4e9cd` / infrastructure `ae02eed` /
schema-ontology `90ddd27`)

---

## Executive Summary

Die PID-Konversation — bislang ein **manueller CLI-Durchlauf** (Trigger per Hand
starten, Socket per Hand starten, Recorder per Hand starten) — läuft jetzt als
**stehender Verbund aus drei Containern** neben der bestehenden
Bus-Infrastruktur:

| Container | Rolle | Cadence |
|---|---|---|
| `regimo-core-trigger` | pollt **alle** RDMO-Projekte, findet PID-Werte (PIDINST, DOI, …), emittiert `edo.pid.request.v1` | Poll alle **24 s**, In-Prozess-Dedup auf `(project_id, sought, handle)` |
| `socket-instrument` | reagiert auf Anfragen: löst den Handle bei handle.net auf, folgt auf B2INST, zieht das Gerätewissen, emittiert `edo.pid.v1` | Ereignis-getrieben (Kafka-Consumer-Gruppe `socket-instrument`) |
| `regimo-core-recorder` | konsumiert `edo.pid.v1`, serialisiert die Statements regimo-konform, persistiert nach Fuseki | Ereignis-getrieben (Consumer-Gruppe `regimo-core-pid`) |

Die **Live-Runde für Projekt 16** ist im Container-Verbund Ende-zu-Ende
verifiziert: Handle `21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8` →
handle.net (200) → B2INST-API (200) → **vollständiger Sensor-Record in Fuseki**
(mehr als der manuelle Vorläufer: Hersteller und Identifier sind jetzt mit in
den Statements).

Zusätzlich wurden **alle vier Fragebogen-Kataloge auf der laufenden RDMO-Instanz
aktualisiert** (oep, kit, zenodo, dublin-core) — die neuen
Instrument-Attribute (`name`, `manufacturer`, `model`, `serial_number`,
`sensor_type`, `location`, `description`) sind dort askable; Projekt 16 kann
nun interaktiv um die Instrument-Fragen ergänzt werden.

---

## 1. Architektur: der stehende Verbund

```mermaid
flowchart LR
    RDMO["RDMO-Instanz\nlocalhost:8000"] -- "Values (HTTP)" --> T[regimo-core-trigger\nContainer, Poll 24 s]
    T -- "edo.pid.request.v1" --> K[(Kafka-Bus\nkafka:29092)]
    K -- "Anfrage" --> SI[socket-instrument\nContainer]
    SI -- "handle.net + B2INST (HTTPS)" --> PID["PID-Quellen\n(PIDINST zuerst)"]
    SI -- "edo.pid.v1 (Wissen)" --> K
    K -- "Wissen" --> REC[regimo-core-recorder\nContainer]
    REC -- "Turtle (SPARQL)" --> F[(Fuseki\nprojects-Datensatz)]
```

* **Ein Container pro Socket** — der `socket-instrument`-Container trägt genau
  eine Reaktionsrolle (`socket-instrument consume`); Core läuft in zwei
  getrennten Rollen-Containern (`pid-request` als Trigger, `pid-record` als
  Recorder), weil Trigger (RDMO-seitig) und Recorder (Fuseki-seitig) andere
  Abhängigkeiten und Ausfallmodi haben.
* **Netzwerk:** alle Container im `regimo-network`; Kafka unter `kafka:29092`;
  Host-Dienste (RDMO `:8000`, Fuseki `:3031`) über `host.docker.internal`.
* **Dedup-Semantik:** der Trigger merkt sich `(project_id, sought, handle)` im
  Prozess — pro Container-**Neustart** wird jede PID genau einmal erneut
  emittiert (ein bewusst einfacher, idempotenter Wiederholungsrahmen; der
  Recorder schreibt dieselben Statements erneut, Fuseki bleibt konsistent).

## 2. Was die Live-Runde gezeigt hat (Verifikationsnachweise)

Ablauf am 2026-12-07, ca. 00:01–00:03 Uhr (Container-Logs):

1. **Trigger** pollt alle 82+ Projekte (GET `…/projects/<id>/values/` durchweg
   HTTP 200) und emittiert die Anfrage für Projekt 16 (PIDINST
   `21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8`).
2. **Socket-instrument** löst den Handle auf:
   `GET https://hdl.handle.net/api/handles/21.11157/9b6cdfb9-…` → **200**;
   folgt der URL auf `https://b2inst.gwdg.de/api/records/9b6cdfb9a4fb…` →
   **200**; emittiert das Wissen auf `edo.pid.v1`.
3. **Robustheit im Dauerbetrieb:** die Demo-Anfrage `inst-001` (Projekt 6, ein
   absichtlich ungültiger Handle) wird **laut verweigert**
   (handle.net → 404, „no knowledge to enrich — CF1-013: no fabricated
   answers"), und der Socket **läuft weiter** — `on_error`-Protokollierung
   statt Crash-Loop.
4. **Recorder** konsumiert `edo.pid.v1` (Consumer-Lag 0 auf allen drei
   Partitionen) und schreibt nach Fuseki.

**Fuseki-Bestand** (`projects`-Datensatz, Default-Graph) für den Sensor
`https://hdl.handle.net/21.11157/9b6cdfb9-…`:

| Prädikat | Objekt | Bemerkung |
|---|---|---|
| `rdf:type` | `sosa:Sensor` | regimo-Klasse laut Interlingua-Schema |
| `dcterms:title` | „KIT-CN-IAI-Bau445-Weather-Station-Weatherstation - FuehlerSysteme eNET International GmbH - FS6002" | aus `metadata/Name` |
| `dcterms:type` | `https://sms-cv.helmholtz.cloud/sms/cv/api/v1/equipmenttypes/108/` | **URI**, aus `InstrumentType/0/instrumentTypeIdentifier/...Value` (uriorcurie-Slot; ein platter Name würde als relative IRI gegen die Fuseki-Basis aufgelöst — bewusst vermieden) |
| `edo:manufacturer` | „FuehlerSysteme eNET International GmbH" | aus `Manufacturer/0/manufacturerName` |
| `edo:identifier` | Blank Node `edo:Identifier` mit `dcterms:identifier` = Handle und `dcterms:type` = `handle` | inlined laut Schema; `handle` ist der korrekte Identifier-Typ für ePIC PIDINST |

Die letzten drei Zeilen (Hersteller + Identifier) **fehlen im manuellen
Vorläufer-Record** — sie belegen, dass die **Container-Runde** (nicht der alte
CLI-Lauf) diesen Record geschrieben hat.

## 3. Catalog-Auffrischung auf der laufenden RDMO-Instanz

Offener Posten aus der vorherigen Runde („did you update the catalogs on the
running instance of rdmo") — erledigt via `rdmo-steward add`:

* **Import:** alle vier Varianten (`oep`, `kit`, `zenodo`, `dublin-core`) in
  harter Abhängigkeitsreihenfolge (attributes → options → sections → catalog,
  `call_command('import', …)` — Upsert by URI, gefahrlos wiederholbar).
* **Verifikation über die RDMO-API:**
  * Die Instrument-Attribute sind live: `…/dataset/instrument/{pidinst, name,
    manufacturer, model, serial_number, sensor_type, location, description}`
    (neue Blatt-IDs 880–886; `pidinst` bleibt 401).
  * Die Fragen existieren (z. B. „What is the name of the instrument?" auf
    `instrument/name`, Question-ID 526) — Projekt 16 kann die
    Instrument-Familie jetzt interaktiv beantworten.
  * Projekt 16 trägt weiterhin den PIDINST-Wert (Value 890 auf Attribut 401);
    die regimo-seitige Anreicherung liegt in Fuseki (Abschnitt 2).

Die OEP-Variante hat damit Platz für das über den Bus erworbene Gerätewissen —
die Attribute, die der Socket aus B2INST ziehen kann, sind askable, auch wenn
Projekt 16 sie noch nicht beantwortet hat.

## 4. Code-Änderungen dieser Runde (alle committet, nichts gepusht)

**Core (Submodule):**

| Commit | Inhalt |
|---|---|
| `da024d4` | `PIDRequest.from_payload` — das serialisierte Notification-Request-Kontrollfeld (Legacy-Form wird weiter toleriert) |
| `57b8986` | Turtle-Subjekt wird als `<https://…>` gewrappt — Fuseki lehnte bare Subjects ab („Undefined prefix: https") |
| `79eb6c1` | `pid-request --poll-seconds` — der stehende Trigger mit Dedup und sauberem Ctrl-C |
| `9f39f97` | `pid-record` überlebt vergiftete Reaktionen (on_error-Logging) |
| `cf2982a` | Engine-Image (Trigger- + Recorder-Rolle, Repo-Root-Build-Kontext) |
| `2a4e9cd` | `PYTHONPATH`-Shadowing gegen das PyPI-`fuseki-proto-tool` (siehe Abschnitt 5) |

**socket-instrument (Komponente, kein Submodule):**

| Commit | Inhalt |
|---|---|
| `6f6eb6a` | Reaktion via `PIDRequest.from_payload` (Notification-Request-Vertrag) |
| `03f6593` | Reaktion ruft `resolver.resolve(handle)` — die alte Callable-Verdrahtung war durch Funktion-Injection-Tests maskiert |
| `0458387` | **b2inst ServiceMapping** — der Live-Handle löst auf `https://b2inst.gwdg.de/records/…` auf (nicht kit-sms): `api_prefix` schreibt `/records/` → `/api/records/` um, Pfad-Walk unterstützt numerische Listenindizes, `metadata/Name` → Titel, `Manufacturer/0/...` → Hersteller, `InstrumentType/0/...` → `sensor_type` (uriorcurie), Identitäts-Verifikation über `metadata/Identifier/identifierValue` |
| `80345aa` | `sensor_type` trägt die SMS-CV-Equipment-Type-URI (nie den platten Namen) |
| `7699223` | `consume` überlebt vergiftete Requests (on_error) |
| `c0d91d4` | Engine-Container (Trigger/Recorder + socket-instrument, je einer) |
| `bd7a4de` | Dockerfile-Fix: PyPI-`fuseki-proto-tool` via `PYTHONPATH` vom Workspace-Quellbaum überschattet |

**Nicht committet (bewusst):** `ALLOWED_HOSTS += host.docker.internal` in
`infrastructure/Servers/rdmo-app/config/settings/local.py` — die
Instanz-Konfiguration ist gitignored; sie lebt nur lokal (RDMO läuft als
`manage.py runserver` im Nutzer-Terminal und hat die Änderung per Auto-Reload
übernommen).

## 5. Fallstricke, die in dieser Runde auftraten (und wie sie gelöst sind)

1. **PyPI-`fuseki-proto-tool` im Container bricht Schema-Pfade:** pip zieht das
   Paket in site-packages, dessen flacher Aufbau `ROOT_DIR`-relative
   Schema-Pfade (`/usr/schema/…`) zerstört. Editable-Installs halfen **nicht**
   (pip erzeugt trotzdem eine echte Kopie). Lösung: `ENV
   PYTHONPATH=/app/infrastructure/fuseki-proto/tool/src` überschattet die
   PyPI-Kopie mit dem Workspace-Quellbaum (`ROOT_DIR=/app`, gemountetes
   `/app/schema` wird gefunden) — in beiden Dockerfiles (`core/Dockerfile`,
   `components/socket-instrument/Dockerfile`).
2. **Pro Service bauen:** der Recorder teilt `core/Dockerfile`, aber compose
   benennt die Images pro Service (`edo-fresh-regimo-core-recorder` ≠
   `…-trigger`). Wird nur eines gebaut, läuft der andere auf dem alten Image.
   Regel: immer `docker compose build regimo-core-trigger regimo-core-recorder
   socket-instrument` gemeinsam; Verifikation über
   `docker image inspect … --format '{{.Id}}'` gegen die Container-Image-ID.
3. **`RDMO_API_TOKEN` muss auf der compose-Kommandozeile stehen**
   (`RDMO_API_TOKEN=… docker compose up -d …`); sonst warnt compose
   („variable is not set") und der Trigger looped auf 401. Ein Root-`.env`-File
   ist ein sinnvoller Nachfolgeschritt.
4. **Autocommit vs. Handler-Erfolg:** confluent-kafka auto-committet ca. 5 s
   nach dem Poll — unabhängig davon, ob der Handler erfolgreich war. Ein
   gecrashteter Handler verbrennt die Message. Deshalb `on_error` in **allen**
   stehenden Loops (Trigger, Socket, Recorder).
5. **URI-Disziplin:** Turtle-Subjekte müssen `<…>`-gewrappt werden
   (Aufruferpflicht), und `sensor_type` ist immer eine URI, nie ein Name.

## 6. Offene Posten

| Posten | Status |
|---|---|
| Container-Recorder bestätigt („recorded") | ✅ erledigt (Fuseki-Beweis + Lag 0) |
| Kataloge auf der RDMO-Instanz aktualisiert | ✅ erledigt (Abschnitt 3) |
| Weitere Sockets: `socket-publication` (DOI), `socket-publisher` (ORCID), `socket-founder` (ROR), jeweils mit eigener Ontologie unter `schema/ontology` | ⬜ offen — gleiche Container-Vorlage wie `socket-instrument` |
| Anreicherung zurück in RDMO schreiben (die aus B2INST gezogenen Antworten als Values in Projekt 16) | ⬜ offen — heute lebt das Wissen regimo-seitig in Fuseki; die RDMO-Fragen sind askable, aber noch unbeanwortet |
| Root-`.env` für compose (RDMO_API_TOKEN, FUSEKI-Zugangsdaten) | ⬜ offen |
| `components/socket-instrument/README.md` um Engine-/Container-Absatz ergänzen | ⬜ offen (nach Nutzerentscheid) |
| Trigger-Dedup über Container-Neustarts hinweg persistieren (z. B. Offsets im Record-Store) | ⬜ bewusst zurückgestellt — ein Duplikat pro Neustart ist idempotent |

## 7. Schlussbewertung

Die Ereignisarchitektur ist von der **Demo** zur **Maschine** geworden: der
PID-Dialog läuft unbemannt, in Containern, mit lautem Fehlerverhalten und
idempotenter Wiederholung, und das erworbene Gerätewissen liegt als
regimo-Record semantisch angereichert in Fuseki. Damit ist der im
Machbarkeitsbericht unter „Was die Studie NICHT vorsah" skizzierte Punkt
„Knowledge on a DOI/PID found → Core emittiert → Sockets konsumieren" für die
PIDINST-Familie **im Betrieb nachgewiesen**. Der gleiche Bauplan (Trigger-Container,
Socket-Container, Recorder-Rolle) ist die Vorlage für DOI, ORCID und ROR.
