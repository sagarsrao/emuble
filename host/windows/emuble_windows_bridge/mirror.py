"""Translate a Windows BLE device description into Bumble services and advertising."""

from __future__ import annotations

import struct
from collections.abc import Iterable
from typing import TYPE_CHECKING

from bumble.att import Attribute
from bumble.core import AdvertisingData, UUID
from bumble.gatt import Characteristic, CharacteristicValue, Service

from .model import DeviceMirror

if TYPE_CHECKING:
    from .provider import BleDeviceProvider

MAX_AD_PACKET_LEN = 31
_AD_TYPE_FLAGS = AdvertisingData.FLAGS
_AD_TYPE_MANUFACTURER = AdvertisingData.MANUFACTURER_SPECIFIC_DATA
_AD_TYPE_COMPLETE_NAME = AdvertisingData.COMPLETE_LOCAL_NAME
_AD_TYPE_SHORT_NAME = AdvertisingData.SHORTENED_LOCAL_NAME
_AD_TYPE_SERVICE_DATA_16 = AdvertisingData.SERVICE_DATA_16_BIT_UUID
_AD_TYPE_SERVICE_UUIDS_128 = AdvertisingData.COMPLETE_LIST_OF_128_BIT_SERVICE_CLASS_UUIDS


def normalize_properties(properties: Iterable[str]) -> tuple[str, ...]:
    """Normalize bleak/GATT property names to the canonical mirror vocabulary."""
    canonical: set[str] = set()
    for raw in properties:
        name = (raw or "").strip().lower()
        if name in ("write-without-response", "write_no_response", "writenr"):
            canonical.add("writeNR")
        elif name in ("read", "write", "notify", "indicate"):
            canonical.add(name)
    return tuple(
        name for name in ("read", "write", "writeNR", "notify", "indicate") if name in canonical
    )


def properties_from(names: Iterable[str]) -> Characteristic.Properties:
    props = Characteristic.Properties(0)
    if "read" in names:
        props |= Characteristic.Properties.READ
    if "write" in names:
        props |= Characteristic.Properties.WRITE
    if "writeNR" in names:
        props |= Characteristic.Properties.WRITE_WITHOUT_RESPONSE
    if "notify" in names:
        props |= Characteristic.Properties.NOTIFY
    if "indicate" in names:
        props |= Characteristic.Properties.INDICATE
    return props


def permissions_from(names: Iterable[str]) -> Attribute.Permissions:
    perms = Attribute.Permissions(0)
    if "read" in names:
        perms |= Attribute.Permissions.READABLE
    if "write" in names or "writeNR" in names:
        perms |= Attribute.Permissions.WRITEABLE
    return perms


def route_key(service_uuid: str | None, char_uuid: str) -> str:
    """Stable key for a characteristic; scoped by service when available."""
    char = (char_uuid or "").lower()
    service = (service_uuid or "").lower()
    return f"{service}/{char}" if service else char


def _uuid16(uuid: str) -> int | None:
    text = (uuid or "").strip().upper().replace("-", "")
    if len(text) == 4:
        try:
            return int(text, 16)
        except ValueError:
            return None
    if len(text) == 32 and text.startswith("0000") and text.endswith("00001000800000805F9B34FB"):
        try:
            return int(text[4:8], 16)
        except ValueError:
            return None
    return None


def _ad_structure(ad_type: int, payload: bytes) -> bytes:
    return bytes([2 + len(payload), ad_type]) + payload


def _append_ad(main: list[bytes], scan: list[bytes], ad_type: int, payload: bytes) -> bool:
    structure = _ad_structure(ad_type, payload)
    if len(b"".join(main)) + len(structure) <= MAX_AD_PACKET_LEN:
        main.append(structure)
        return True
    if len(b"".join(scan)) + len(structure) <= MAX_AD_PACKET_LEN:
        scan.append(structure)
        return True
    return False


def build_advertising(
    device: DeviceMirror | None = None,
    *,
    name: str | None = None,
    manufacturer_data: dict[int, bytes] | None = None,
    service_data: dict[str, bytes] | None = None,
    service_uuids: Iterable[str] = (),
) -> tuple[bytes, bytes | None, str]:
    """Build 31-byte advertisement and optional scan-response payloads.

    Manufacturer data is prioritized because model-matching apps commonly identify a
    peripheral by its manufacturer-specific payload. The name and remaining fields
    spill into the scan response when the main packet is full.
    """
    if device is not None:
        name = name if name is not None else device.device.display_name
        manufacturer_data = (
            manufacturer_data if manufacturer_data is not None else device.device.manufacturer_data
        )
        service_data = service_data if service_data is not None else device.device.service_data
        service_uuids = service_uuids or device.device.service_uuids

    advertised_name = name or "Windows BLE Bridge"
    main: list[bytes] = [_ad_structure(_AD_TYPE_FLAGS, b"\x06")]
    scan: list[bytes] = []

    for company_id, payload in sorted((manufacturer_data or {}).items()):
        mfg = struct.pack("<H", company_id) + payload
        _append_ad(main, scan, _AD_TYPE_MANUFACTURER, mfg)
    name_bytes = advertised_name.encode("utf-8")
    name_type = _AD_TYPE_COMPLETE_NAME
    if len(name_bytes) > 29:
        name_bytes = name_bytes[:29]
        name_type = _AD_TYPE_SHORT_NAME
        advertised_name = name_bytes.decode("utf-8", errors="ignore")
    _append_ad(main, scan, name_type, name_bytes)

    for uuid, value in (service_data or {}).items():
        short = _uuid16(uuid)
        if short is None:
            continue
        payload = struct.pack("<H", short) + value
        _append_ad(main, scan, _AD_TYPE_SERVICE_DATA_16, payload)

    for uuid in service_uuids:
        try:
            payload = UUID(uuid).uuid_128_bytes
        except (ValueError, TypeError):
            continue
        if not _append_ad(main, scan, _AD_TYPE_SERVICE_UUIDS_128, payload):
            break

    return b"".join(main), (b"".join(scan) if scan else None), advertised_name


def build_services(
    mirror: DeviceMirror, provider: BleDeviceProvider
) -> tuple[list[Service], dict[str, Characteristic]]:
    """Create Bumble services whose reads/writes forward to the real device."""
    services: list[Service] = []
    char_by_key: dict[str, Characteristic] = {}

    for service_spec in mirror.services:
        characteristics: list[Characteristic] = []
        for char_spec in service_spec.characteristics:
            names = normalize_properties(char_spec.properties)
            service_uuid = char_spec.service_uuid or service_spec.uuid
            char_uuid = char_spec.uuid
            with_response = "write" in names

            def make_read(svc: str, uuid: str):
                async def _read(_connection):
                    return await provider.read(svc, uuid)
                return _read

            def make_write(svc: str, uuid: str, response: bool):
                async def _write(_connection, value):
                    await provider.write(svc, uuid, bytes(value), response)
                return _write

            characteristic = Characteristic(
                char_uuid,
                properties_from(names),
                permissions_from(names),
                CharacteristicValue(
                    read=make_read(service_uuid, char_uuid) if "read" in names else None,
                    write=make_write(service_uuid, char_uuid, with_response)
                    if ("write" in names or "writeNR" in names) else None,
                ),
            )
            characteristics.append(characteristic)
            key = route_key(service_uuid, char_uuid)
            char_by_key[key] = characteristic
            char_by_key.setdefault(char_uuid.lower(), characteristic)

        services.append(Service(service_spec.uuid, characteristics))

    return services, char_by_key


def gatt_shape(mirror: DeviceMirror) -> tuple:
    """Fingerprint of service/characteristic UUIDs and properties."""
    return tuple(
        (
            service.uuid.lower(),
            tuple(
                (char.uuid.lower(), normalize_properties(char.properties))
                for char in service.characteristics
            ),
        )
        for service in mirror.services
    )
