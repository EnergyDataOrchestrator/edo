"""Resolver tests for socket-instrument (fake transport, no network)."""

from __future__ import annotations

import pytest

from socket_instrument.resolver import (
    HANDLE_API,
    PIDINSTResolver,
    ResolverError,
    SERVICE_MAPPINGS,
)


class FakeResponse:
    def __init__(self, data=None, status_code=200):
        self._data = data
        self.status_code = status_code

    def json(self):
        if self._data is None:
            raise ValueError("no body")
        return self._data


class FakeTransport:
    """Routes fake GETs by URL prefix (handle API vs service records)."""

    def __init__(self, records: dict[str, object]):
        self.records = records
        self.calls: list[str] = []

    def get(self, url: str) -> FakeResponse:
        self.calls.append(url)
        for prefix, data in self.records.items():
            if url.startswith(prefix):
                return FakeResponse(data)
        return FakeResponse(status_code=404)


HANDLE = "21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8"
SMS_URL = "https://sms.atmohub.kit.edu/backend/api/v1/devices/67/"
B2INST_URL = "https://b2inst.gwdg.de/records/9b6cdfb9a4fb4269af041ef94588f5a8"
B2INST_API = "https://b2inst.gwdg.de/api/records/9b6cdfb9a4fb4269af041ef94588f5a8"
SMS_DEVICE = {
    "data": {"attributes": {
        "short_name": "KIT-CN-IAI-Bau445-Weather-Station-Weatherstation",
        "long_name": "",
        "manufacturer_name": "FuehlerSysteme eNET International GmbH",
        "model": "FS6002",
        "serial_number": "",
        "device_type_name": "Weather station",
        "description": "",
        "persistent_identifier": HANDLE,
    }},
}


def _transport(**records) -> FakeTransport:
    base = {HANDLE_API: {"responseCode": 1, "handle": HANDLE,
                         "values": [{"type": "URL",
                                     "data": {"value": SMS_URL}}]},
            SMS_URL: SMS_DEVICE}
    base.update(records)
    return FakeTransport(base)


def test_resolver_maps_the_kit_sms_device_onto_the_regimo_sensor():
    resolver = PIDINSTResolver(transport=_transport())
    statements = resolver.resolve(HANDLE)
    assert len(statements) == 1
    statement = statements[0]
    assert statement.iri == f"https://hdl.handle.net/{HANDLE}"
    content = statement.content
    assert content["title"] == "KIT-CN-IAI-Bau445-Weather-Station-Weatherstation"
    assert content["manufacturer"] == "FuehlerSysteme eNET International GmbH"
    assert content["model"] == "FS6002"
    assert content["sensor_type"] == "Weather station"
    assert content["identifier"] == {"identifier_value": HANDLE,
                                     "identifier_type": "handle"}
    # empty source fields are omitted, never invented
    assert "serial_number" not in content
    assert "description" not in content


B2INST_RECORD = {
    "id": "yc77c-d6x23",
    "metadata": {
        "Name": "KIT-CN-IAI-Bau445-Weather-Station-Weatherstation - "
                "FuehlerSysteme eNET International GmbH  - FS6002",
        "Identifier": {"identifierType": "Handle",
                       "identifierValue": HANDLE},
        "InstrumentType": [
            {"instrumentTypeName": "Weatherstation",
             "instrumentTypeIdentifier": {
                 "instrumentTypeIdentifierType": "URL",
                 "instrumentTypeIdentifierValue":
                     "https://sms-cv.helmholtz.cloud/sms/cv/api/v1/"
                     "equipmenttypes/108/"}}],
        "Manufacturer": [
            {"manufacturerName":
             "FuehlerSysteme eNET International GmbH"}],
        "LandingPage": "https://sms.atmohub.kit.edu/devices/67",
    },
}


def test_resolver_maps_the_b2inst_record_onto_the_regimo_sensor():
    transport = _transport(**{
        HANDLE_API: {"values": [{"type": "URL",
                                 "data": {"value": B2INST_URL}}]},
        B2INST_API: B2INST_RECORD,
    })
    statements = PIDINSTResolver(transport=transport).resolve(HANDLE)
    content = statements[0].content
    assert content["title"] == B2INST_RECORD["metadata"]["Name"]
    assert content["manufacturer"] == \
        "FuehlerSysteme eNET International GmbH"
    assert content["sensor_type"] == \
        "https://sms-cv.helmholtz.cloud/sms/cv/api/v1/equipmenttypes/108/"
    assert content["identifier"] == {"identifier_value": HANDLE,
                                     "identifier_type": "handle"}
    # the resolved human page was rewritten to the JSON API before fetching
    assert B2INST_API in transport.calls
    # nothing is invented for fields the source does not carry
    assert "model" not in content
    assert "serial_number" not in content
    assert "description" not in content


def test_resolver_fetches_the_handle_api_first():
    transport = _transport()
    PIDINSTResolver(transport=transport).resolve(HANDLE)
    assert transport.calls[0] == HANDLE_API + HANDLE
    assert SMS_URL in transport.calls


def test_unregistered_handle_is_loud():
    transport = FakeTransport({})
    with pytest.raises(ResolverError, match="not registered"):
        PIDINSTResolver(transport=transport).resolve("21.11157/unknown")


def test_handle_without_url_value_is_loud():
    transport = FakeTransport({HANDLE_API: {"responseCode": 1,
                                            "values": [{"type": "EMAIL",
                                                        "data": {}}]}})
    with pytest.raises(ResolverError, match="no URL value"):
        PIDINSTResolver(transport=transport).resolve(HANDLE)


def test_unmapped_service_url_is_loud():
    transport = FakeTransport({HANDLE_API: {"values": [{"type": "URL",
                                                        "data": {"value":
            "https://unknown.example.org/records/1"}}]}})
    with pytest.raises(ResolverError, match="no PIDINST service mapping"):
        PIDINSTResolver(transport=transport).resolve(HANDLE)


def test_identifier_mismatch_is_loud():
    other = dict(SMS_DEVICE["data"]["attributes"],
                 persistent_identifier="21.11157/other")
    transport = _transport(**{SMS_URL: {"data": {"attributes": other}}})
    with pytest.raises(ResolverError, match="handle mismatch"):
        PIDINSTResolver(transport=transport).resolve(HANDLE)


def test_empty_handle_is_loud():
    with pytest.raises(ResolverError, match="handle"):
        PIDINSTResolver(transport=FakeTransport({})).resolve("  ")


def test_the_declarative_mapping_table_covers_the_kit_sms_service():
    names = [m.name for m in SERVICE_MAPPINGS]
    assert "kit-sms" in names
    kit_sms = next(m for m in SERVICE_MAPPINGS if m.name == "kit-sms")
    assert kit_sms.url_prefix.startswith("https://sms.atmohub.kit.edu/")
    assert kit_sms.identifier_path.endswith("persistent_identifier")


def test_the_declarative_mapping_table_covers_b2inst():
    names = [m.name for m in SERVICE_MAPPINGS]
    assert "b2inst" in names
    b2inst = next(m for m in SERVICE_MAPPINGS if m.name == "b2inst")
    assert b2inst.url_prefix == "https://b2inst.gwdg.de/records/"
    assert b2inst.api_prefix == "https://b2inst.gwdg.de/api/records/"
    assert b2inst.identifier_path.endswith("Identifier/identifierValue")


# -- linkml-map method (REF-011 Wave 2) -----------------------------------------


def test_instrument_method_defaults_to_linkml_map():
    assert PIDINSTResolver(transport=FakeTransport({})).method == "linkml-map"


def test_instrument_linkml_map_matches_bespoke_on_the_kit_sms_device():
    bespoke = PIDINSTResolver(transport=_transport(),
                              method="bespoke").resolve(HANDLE)
    linkml_map = PIDINSTResolver(transport=_transport(),
                                 method="linkml-map").resolve(HANDLE)
    assert linkml_map == bespoke
    content = linkml_map[0].content
    assert content["title"] == \
        "KIT-CN-IAI-Bau445-Weather-Station-Weatherstation"
    assert content["manufacturer"] == \
        "FuehlerSysteme eNET International GmbH"
    assert content["model"] == "FS6002"
    assert content["sensor_type"] == "Weather station"
    assert content["identifier"] == {"identifier_value": HANDLE,
                                     "identifier_type": "handle"}
    # empty source fields are omitted (map None values dropped by the driver)
    assert "serial_number" not in content
    assert "description" not in content


def test_instrument_linkml_map_matches_bespoke_on_the_b2inst_record():
    def transport():
        return _transport(**{
            HANDLE_API: {"values": [{"type": "URL",
                                     "data": {"value": B2INST_URL}}]},
            B2INST_API: B2INST_RECORD,
        })

    bespoke = PIDINSTResolver(transport=transport(),
                              method="bespoke").resolve(HANDLE)
    linkml_map = PIDINSTResolver(transport=transport(),
                                 method="linkml-map").resolve(HANDLE)
    assert linkml_map == bespoke
    content = linkml_map[0].content
    assert content["title"] == B2INST_RECORD["metadata"]["Name"]
    assert content["manufacturer"] == \
        "FuehlerSysteme eNET International GmbH"
    assert content["sensor_type"] == \
        "https://sms-cv.helmholtz.cloud/sms/cv/api/v1/equipmenttypes/108/"
    assert content["identifier"] == {"identifier_value": HANDLE,
                                     "identifier_type": "handle"}
    assert "model" not in content
    assert "serial_number" not in content
    assert "description" not in content


def test_instrument_linkml_map_missing_identifier_is_loud():
    attributes = dict(SMS_DEVICE["data"]["attributes"])
    del attributes["persistent_identifier"]
    transport = _transport(**{
        SMS_URL: {"data": {"attributes": attributes}}})
    with pytest.raises(ResolverError, match="no persistent identifier"):
        PIDINSTResolver(transport=transport,
                        method="linkml-map").resolve(HANDLE)


def test_instrument_linkml_map_identifier_mismatch_is_loud():
    other = dict(SMS_DEVICE["data"]["attributes"],
                 persistent_identifier="21.11157/other")
    transport = _transport(**{SMS_URL: {"data": {"attributes": other}}})
    with pytest.raises(ResolverError, match="handle mismatch"):
        PIDINSTResolver(transport=transport,
                        method="linkml-map").resolve(HANDLE)


def test_unknown_instrument_method_is_loud():
    with pytest.raises(ResolverError,
                       match="unknown PIDINST resolution method"):
        PIDINSTResolver(transport=FakeTransport({}), method="regex-magic")
