"""Data structures shared by the Windows BLE provider and the netsim mirror."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class DiscoveredDevice:
    """A physical BLE peripheral observed by the Windows host radio."""

    address: str
    name: str = ""
    rssi: int | None = None
    local_name: str | None = None
    # Windows bleak reports manufacturer data keyed by 16-bit company ID.
    manufacturer_data: dict[int, bytes] = field(default_factory=dict)
    service_data: dict[str, bytes] = field(default_factory=dict)
    service_uuids: tuple[str, ...] = ()

    @property
    def display_name(self) -> str:
        return self.local_name or self.name or "(unnamed)"


@dataclass(frozen=True)
class CharacteristicSpec:
    """One GATT characteristic to mirror into the Android Emulator."""

    uuid: str
    service_uuid: str
    # Canonical property names: read, write, writeNR, notify, indicate.
    properties: tuple[str, ...]


@dataclass(frozen=True)
class ServiceSpec:
    uuid: str
    characteristics: tuple[CharacteristicSpec, ...]


@dataclass(frozen=True)
class DeviceMirror:
    """The GATT layout and advertisement of the physical device being mirrored."""

    device: DiscoveredDevice
    services: tuple[ServiceSpec, ...]

    @property
    def characteristic_count(self) -> int:
        return sum(len(service.characteristics) for service in self.services)
