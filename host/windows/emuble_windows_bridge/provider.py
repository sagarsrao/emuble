"""Windows BLE provider backed by bleak's WinRT (Windows.Devices.Bluetooth) backend."""

from __future__ import annotations

import sys
from collections.abc import Callable
from typing import Any, Protocol

from .mirror import normalize_properties, route_key
from .model import CharacteristicSpec, DeviceMirror, DiscoveredDevice, ServiceSpec


class WinRTUnavailableError(RuntimeError):
    """Raised when the Windows WinRT BLE stack cannot be loaded."""


class BleDeviceProvider(Protocol):
    """Minimal GATT central interface required by the netsim bridge."""

    connected: bool
    disconnected_callback: Callable[[], None] | None

    async def read(self, service_uuid: str, characteristic_uuid: str) -> bytes: ...
    async def write(
        self,
        service_uuid: str,
        characteristic_uuid: str,
        value: bytes,
        with_response: bool,
    ) -> None: ...
    async def subscribe(
        self,
        service_uuid: str,
        characteristic_uuid: str,
        enabled: bool,
        on_value: Callable[[bytes], None],
    ) -> None: ...
    async def close(self) -> None: ...


def _bleak() -> Any:
    if sys.platform != "win32":
        raise WinRTUnavailableError(
            "Windows.Devices.Bluetooth (WinRT) is only available on Windows. "
            "The netsim mirror logic can be unit tested elsewhere, but live BLE "
            "requires a Windows host with a Bluetooth LE radio."
        )
    try:
        import bleak
    except (ImportError, OSError) as error:
        raise WinRTUnavailableError(
            "Could not load bleak/WinRT. Install dependencies with: "
            "pip install -r host/windows/requirements.txt"
        ) from error
    return bleak


class BleakWindowsProvider:
    """Connects to a physical BLE peripheral using WinRT through bleak."""

    def __init__(self, timeout: float = 30.0) -> None:
        self.timeout = timeout
        self.connected = False
        self.disconnected_callback: Callable[[], None] | None = None
        self._client: Any = None
        self._characteristics: dict[str, Any] = {}
        self._notification_tokens: dict[str, Any] = {}

    @staticmethod
    async def discover(
        timeout: float = 10.0,
        *,
        name: str | None = None,
        address: str | None = None,
        service_uuid: str | None = None,
    ) -> list[DiscoveredDevice]:
        """Scan for nearby BLE advertisements using the Windows radio."""
        bleak = _bleak()
        results = await bleak.BleakScanner.discover(
            timeout=timeout,
            return_adv=True,
            service_uuids=[service_uuid] if service_uuid else None,
        )
        devices: list[DiscoveredDevice] = []
        for ble_device, adv in results.values():
            discovered = DiscoveredDevice(
                address=ble_device.address,
                name=ble_device.name or "",
                rssi=adv.rssi,
                local_name=adv.local_name,
                manufacturer_data={cid: bytes(value) for cid, value in adv.manufacturer_data.items()},
                service_data={str(uuid): bytes(value) for uuid, value in adv.service_data.items()},
                service_uuids=tuple(adv.service_uuids or ()),
            )
            if address and discovered.address.lower() != address.lower():
                continue
            if name and name.lower() not in discovered.display_name.lower():
                continue
            devices.append(discovered)
        devices.sort(key=lambda item: item.rssi if item.rssi is not None else -999, reverse=True)
        return devices

    async def connect(self, device: DiscoveredDevice) -> DeviceMirror:
        """Connect to a peripheral and return its discovered GATT mirror."""
        bleak = _bleak()
        self._client = bleak.BleakClient(
            device.address,
            disconnected_callback=self._on_disconnect,
            timeout=self.timeout,
        )
        await self._client.connect()
        self.connected = True

        self._characteristics.clear()
        services: list[ServiceSpec] = []
        for service in self._client.services:
            chars: list[CharacteristicSpec] = []
            for char in service.characteristics:
                names = normalize_properties(char.properties)
                service_uuid = char.service_uuid or service.uuid
                chars.append(
                    CharacteristicSpec(
                        uuid=char.uuid,
                        service_uuid=service_uuid,
                        properties=names,
                    )
                )
                self._characteristics[route_key(service_uuid, char.uuid)] = char
            services.append(
                ServiceSpec(
                    uuid=service.uuid,
                    characteristics=tuple(chars),
                )
            )
        return DeviceMirror(device=device, services=tuple(services))

    def _on_disconnect(self, _client: Any) -> None:
        self.connected = False
        self._notification_tokens.clear()
        if self.disconnected_callback is not None:
            self.disconnected_callback()

    def _resolve_characteristic(self, service_uuid: str, char_uuid: str) -> Any:
        if self._client is None or not self.connected:
            raise ConnectionError("Not connected to the physical BLE device")
        key = route_key(service_uuid, char_uuid)
        char = self._characteristics.get(key) or self._characteristics.get(char_uuid.lower())
        if char is None:
            raise KeyError(f"Characteristic not found: {service_uuid}/{char_uuid}")
        return char

    async def read(self, service_uuid: str, characteristic_uuid: str) -> bytes:
        char = self._resolve_characteristic(service_uuid, characteristic_uuid)
        return bytes(await self._client.read_gatt_char(char, use_cached=False))

    async def write(
        self,
        service_uuid: str,
        characteristic_uuid: str,
        value: bytes,
        with_response: bool,
    ) -> None:
        char = self._resolve_characteristic(service_uuid, characteristic_uuid)
        await self._client.write_gatt_char(char, value, response=with_response)

    async def subscribe(
        self,
        service_uuid: str,
        characteristic_uuid: str,
        enabled: bool,
        on_value: Callable[[bytes], None],
    ) -> None:
        char = self._resolve_characteristic(service_uuid, characteristic_uuid)
        key = route_key(service_uuid, characteristic_uuid)

        def _callback(_sender: Any, data: bytearray) -> None:
            on_value(bytes(data))

        if enabled:
            if key in self._notification_tokens:
                return
            await self._client.start_notify(char, _callback)
            self._notification_tokens[key] = True
        else:
            if key not in self._notification_tokens:
                return
            await self._client.stop_notify(char)
            self._notification_tokens.pop(key, None)

    async def close(self) -> None:
        if self._client is None:
            return
        tokens = list(self._notification_tokens)
        for key in tokens:
            try:
                await self._client.stop_notify(self._characteristics[key])
            except Exception:
                pass
        self._notification_tokens.clear()
        try:
            await self._client.disconnect()
        finally:
            self.connected = False
            self._client = None


async def discover_devices(
    timeout: float = 10.0,
    *,
    name: str | None = None,
    address: str | None = None,
    service_uuid: str | None = None,
) -> list[DiscoveredDevice]:
    """Convenience wrapper around :meth:`BleakWindowsProvider.discover`."""
    return await BleakWindowsProvider.discover(
        timeout=timeout, name=name, address=address, service_uuid=service_uuid
    )
