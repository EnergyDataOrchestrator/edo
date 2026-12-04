---
id: SMS Device-Properties vollständig exportieren (157–161)
type: user-story
epic: "[[CF1]]"
status: done
priority: high
assignee: "@me"
created: 2026-11-19
due: 05.02.2027
tags:
  - feado/03
  - cf2-003/finding-F7
---

## Business Context
> **As a** Researcher
> **I want to** export the remaining SMS device-property files for device 67
> **So that** the full sensor is machine-interpretable and the SMS → internal-format transformation (CF2-003/CF2-004) has the complete source data

---

## Acceptance Criteria
- [x] **Scenario:** All referenced device properties covered by machine-readable files
	- **Given:** Device 67 (`device-67.json`, `relationships.device_properties.data`) references property ids **157, 158, 159, 160, 161**, but only **159** has a file (`device-67-property-159-air-temperature.json`)
	- **When:** The missing property files (157, 158, 160, 161) are fetched from the SMS backend and stored in `07_Fragments/scripts/sms/`
	- **Then:** Every `id` in the device-67 property list has a corresponding `device-67-property-<id>-<slug>.json` file, and the SMS → internal-format transformation maps each property to a `MeasuredProperty`
- [x] **Scenario:** Exported files follow the SMS convention
	- **Given:** The existing property 159 file (JSON:API `device_property` structure, attributes `measuring_range_min/max`, `unit_uri`/`unit_name`, `property_uri`/`property_name`, `compartment_*`, `sampling_media_*`, `aggregation_type_*`, `accuracy`/`resolution`, relationships `device`/`created_by`/`updated_by`)
	- **When:** Each new file is exported from the SMS API endpoint `…/backend/api/v1/device-properties/<id>` with filename `device-67-property-<id>-<slug>.json` (slug = kebab-case of `property_name`, e.g. `air-temperature`)
	- **Then:** All files in `sms/` are structurally consistent and reference device 67 via `relationships.device`
- [x] **Scenario:** Sensor property coverage complete (trace to internal format)
	- **Given:** The internal-format `MeasuredProperty` is the target of the SMS → internal transformation
	- **When:** The transformation (CF2-003 `trip.py` / CF2-004 `agnostic_trip.py`) runs against the complete set of property files
	- **Then:** The internal-format instance carries a `MeasuredProperty` for every device-67 property (157–161), and no property is dropped for missing data

---

## Technical Context & Resources
- **Origin:** finding **F7** in `scripts/trafos/README.md` §6 ("Only device property 159 is available as a file; device 67 references properties 157–161. Export the remaining property files to cover the full sensor.").
- **Device record:** `projecting_spaces/EDO/Artefacts/07_Fragments/scripts/sms/device-67.json` — `links.self` = `/backend/api/v1/devices/67`; `device_properties` lists ids 157, 159, 158, 160, 161.
- **SMS API:** https://sms.atmohub.kit.edu/backend/api/v1/device-properties/<id> (property 159 `links.self` pattern). Device 67 = KIT AtmoHub weather station (FS6002, "KIT-CN-IAI-Bau445-Weather-Station-Weatherstation").
- **Existing file:** `device-67-property-159-air-temperature.json` (property_name "Air temperature", unit °C, measuring range −80…60, compartment Atmosphere, property_uri `…/measuredquantities/4/`).
- **Filename convention:** `device-67-property-<id>-<slug>.json`; keep `scripts/sms/` as the deliverable directory (CF1-005 fragment `03_P03_S03_sms-sensor-description.md`).
- **Internal-format target:** `scripts/internal-format/05_P05_S05_internal-format.schema.json` — `MeasuredProperty` (matched via SMS control-vocabulary URIs, e.g. `unit_uri`, `property_uri`).
- **Alignment:** completes the SMS **source** acquisition of [[CF1-005-SMS-sensor-description]] (DTO) so CF2-003/CF2-004 have the full dataset, and provides the missing input for the DMP↔SMS linkage card [[CF2-005-DMP-SMS-linkage]].
- **Deliverables (2026-11-19, F7):** `device-67-property-157-wind-speed.json`, `device-67-property-158-wind-direction.json`, `device-67-property-160-relative-humidity.json`, `device-67-property-161-atmospheric-pressure.json` (JSON:API `device_property`, fetched from the SMS backend).
- **⚠️ Known discrepancy:** property 159's SMS measuring range (−80…60 °C) contradicts the FS6002 datasheet (−40…+80 °C); datasheet taken as authority (CF1-005). The other properties (157/158/160/161) carry plausible ranges (wind 0…75 m/s, direction 0…360°, humidity 0…100 %, pressure 500…1200 hPa) with **no** datasheet cross-check yet — see activity log for the accuracy/resolution gap.

## Activity Log / Notes
- *2026-11-19:* Card created from backlog finding **F7** (CF2-003/CF2-004 findings catalogue). Only property 159 is exported today; device 67 references 157–161. This card covers exporting the missing files so the full sensor is machine-interpretable.
- *2026-11-19:* **F7 done.** Exported the four missing SMS device-property records (157 wind speed, 158 wind direction, 160 relative humidity, 161 atmospheric pressure) from `https://sms.atmohub.kit.edu/backend/api/v1/device-properties/<id>` into `scripts/sms/` per the `device-67-property-<id>-<slug>.json` convention. All five files (157–161) parse as JSON:API `device_property`, reference device 67, and the id coverage of `device-67.json` is verified complete (script check → `COVERED: True`). `trafos/README.md` §6 F7 → Resolved; fragment `03_P03_S03_sms-sensor-description.md` updated with full property table + resolve/aggregation notes.
	- **Findings while exporting:** (a) 158 has aggregation `Circular maximum distribution` (`.../aggregationtypes/8/`) — not an arithmetic mean; (b) only 161 carries a `resolution` (0.1 hPa); all other accuracy/resolution fields are `null` (SMS not filled). → datasheet cross-check for 157/158/160/161 pending (mirrors the CF1-005 finding for 159), flagged as a follow-up.
	- **Note:** `accuracy`/`resolution` = `null` for wind/humidity; if these are needed for CF2-003/004 MeasuredProperty mapping, they must come from the FS6002 datasheet rather than SMS.
