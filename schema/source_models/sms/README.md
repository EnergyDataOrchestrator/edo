# `schema/source_models/sms/` — SMS source model

The SMS (Sensor Management System) device/property source model.

## Contents

| file | what it is | provenance |
|------|------------|------------|
| `sms-source-schema.yaml` | SMS device/property LinkML source schema (CF1-007); promoted from `07_Fragments/scripts/linkml/05_P05_S05_sms-schema.yaml` | hand-authored |
| `sms-erd.mmd` | Mermaid ER diagram of the SMS source schema (`sms-source-schema.yaml`) | generated; see `schema/linkml-diagrams.md` |

## Scenario sensor — weather station FuehlerSysteme FS6002 (CF1-003)

Formal description of the scenario sensor from CF1-003 (low-level example,
air-temperature measurement series) in the SMS (Sensor Management System)
format.

### Identification

| field | value |
|---|---|
| SMS device | `https://sms.atmohub.kit.edu/devices/67` (instance: KIT AtmoHub) |
| SMS API | `https://sms.atmohub.kit.edu/backend/api/v1/devices/67` |
| Persistent identifier (Handle) | `21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8` (B2INST, EUDAT DataHub) |
| Name | `KIT-CN-IAI-Bau445-Weather-Station-Weatherstation` |
| Equipment type | Weather station (`https://sms-cv.helmholtz.cloud/sms/cv/api/v1/equipmenttypes/54/`) |
| Manufacturer | FuehlerSysteme eNET International GmbH |
| Model | FS6002 |
| Owner | Karlsruhe Institute of Technology (KIT) |
| Visibility | public (`is_public: true`) |

### Measured quantity: air temperature

SMS device property **159**
(`https://sms.atmohub.kit.edu/backend/api/v1/device-properties/159`):

| field | value |
|---|---|
| Property (CV) | Air temperature — `.../measuredquantities/4/` |
| Unit | °C — `.../units/51/` |
| Measurement range (SMS) | −80.0 … 60.0 °C (see discrepancy below) |
| Sampling media | Air (`.../samplingmedia/9/`) |
| Compartment | Atmosphere (`.../compartments/1/`) |
| Aggregation | Average (`.../aggregationtypes/1/`) |
| Accuracy (SMS) | not documented (`null`) |
| Resolution (SMS) | not documented (`null`) |
| Label | Air Temperature |

### Accuracy & resolution (authority: datasheet)

Source: **Bedienungsanleitung Wetterstation FS6002** (stored in SMS as device
attachment 395, p. 66 "Technische Daten" —
`https://sms.atmohub.kit.edu/backend/api/v1/device-attachments/395/file/bedienungsanleitung_fs6002_deu.pdf`):

- **Measurement range:** −40 … +80 °C
- **Accuracy:** ±0.3 K @ 25 °C; ±1.0 K over −40 … +80 °C
- **Resolution:** 0.1 K

### Discrepancy: measurement range

The range stored in the SMS record (−80 … 60 °C) deviates from the datasheet
(−40 … +80 °C). The datasheet is authoritative; the SMS record should be
corrected. Until then EDO uses the datasheet range: **−40 … +80 °C**.

### Further device properties (device properties 157–161)

| ID | Property | Unit | Range (SMS) | Measured quantity (CV) | Aggregation |
|---|---|---|---|---|---|
| 157 | Wind speed | m/s | 0.0 … 75.0 | `.../measuredquantities/172/` | Average |
| 158 | Wind direction | ° | 0.0 … 360.0 | `.../measuredquantities/170/` | Circular maximum distribution |
| 159 | **Air temperature** | °C | −80.0 … 60.0 (see discrepancy) | `.../measuredquantities/4/` | Average |
| 160 | Relative humidity | % | 0.0 … 100.0 | `.../measuredquantities/124/` | Average |
| 161 | Atmospheric pressure | hPa | 500.0 … 1200.0 | `.../measuredquantities/3/` | Average |

Aggregation/resolution notes (2026-11-19, export F7):

- **158 (wind direction):** aggregation type `Circular maximum distribution`
  (`.../aggregationtypes/8/`) — not an arithmetic mean.
- **161 (atmospheric pressure):** the only property with a **resolution**
  (`0.1 hPa`, `.../units/57/`); all others are `null`.
- All five properties reference compartment `Atmosphere`
  (`.../compartments/1/`) and sampling media `Air` (`.../samplingmedia/9/`).

### Machine-readable representation

The SMS API records (JSON:API) are preserved in `testing/sms/`:

- `device-67.json` — full device record
- `device-67-property-157-wind-speed.json`
- `device-67-property-158-wind-direction.json`
- `device-67-property-159-air-temperature.json`
- `device-67-property-160-relative-humidity.json`
- `device-67-property-161-atmospheric-pressure.json`

> All five device-property files (157–161) have been exported since
> 2026-11-19 (F7); their ids cover the `device_properties` referenced in
> `device-67.json` completely (verified). Only air temperature (159) carries
> the datasheet authority (range −40 … +80 °C, see discrepancy above).

Related EDO workflow: scenario/time frame/sampling in
`projecting_spaces/EDO/Artefacts/07_Fragments/01_Definition_low_level_Beispiel.md`
(air temperature, 15-minute sampling interval, 2026-07-01 … 2026-09-30). The
SMS record is one of the information sources (alongside DMP/RDMO) for the
internal format (CF1-006) and its LinkML schemas (CF1-007).
