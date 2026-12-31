"""Publish a physical Windows BLE peripheral to the Android Emulator via netsim."""

from __future__ import annotations

import asyncio
import time
from typing import Any

from bumble.device import AdvertisingType, Device
from bumble.hci import Address, OwnAddressType
from bumble.transport import open_transport_or_link

from .mirror import build_advertising, build_services, normalize_properties, route_key
from .model import DeviceMirror
from .provider import BleDeviceProvider

DEFAULT_PERIPHERAL_ADDRESS = "F0:F1:F2:F3:F4:F5"


class NetsimBridge:
    """Bridges reads, writes, and notifications between WinRT and netsim."""

    def __init__(
        self,
        provider: BleDeviceProvider,
        mirror: DeviceMirror,
        *,
        peripheral_address: str = DEFAULT_PERIPHERAL_ADDRESS,
        idle_timeout: float = 120.0,
        notification_timeout: float = 5.0,
    ) -> None:
        self.provider = provider
        self.mirror = mirror
        self.peripheral_address = peripheral_address
        self.idle_timeout = idle_timeout
        self.notification_timeout = notification_timeout
        self.advertising_data, self.scan_response, self.advertised_name = build_advertising(mirror)
        self.device: Device | None = None
        self.char_by_key: dict[str, Any] = {}
        self._active_connection: Any = None
        self._last_activity = 0.0
        self._background_tasks: set[asyncio.Task] = set()
        self._real_disconnected: asyncio.Event | None = None

    def _spawn(self, coroutine: Any, *, critical: bool = False) -> asyncio.Task:
        task = asyncio.create_task(coroutine)
        self._background_tasks.add(task)

        def _done(finished: asyncio.Task) -> None:
            self._background_tasks.discard(finished)
            if finished.cancelled():
                return
            error = finished.exception()
            if error is None:
                return
            if critical:
                print(f"[bridge] critical task failed: {error!r}")
                for pending in list(self._background_tasks):
                    pending.cancel()
                if self._real_disconnected is not None:
                    self._real_disconnected.set()
            else:
                print(f"[bridge] task failed: {error!r}")

        task.add_done_callback(_done)
        return task

    def _mark_activity(self) -> None:
        self._last_activity = time.monotonic()

    def on_real_value(self, service_uuid: str, char_uuid: str, data: bytes) -> None:
        """Forward a notification/indication from the real device to the emulator."""
        key = route_key(service_uuid, char_uuid)
        characteristic = self.char_by_key.get(key) or self.char_by_key.get(char_uuid.lower())
        if characteristic is None:
            print(f"[device -> android] ignoring unknown characteristic {key}")
            return
        self._mark_activity()
        print(f"[device -> android] NOTIFY {key}: {data.hex(' ')}")
        if self.device is not None:
            try:
                self.device.notify_subscribers(characteristic, value=data)
            except Exception as error:
                print(f"[device -> android] notify failed: {error}")

    def on_real_disconnect(self) -> None:
        print("[bridge] physical BLE device disconnected; stopping mirror.")
        if self._real_disconnected is not None:
            self._real_disconnected.set()

    async def start_subscriptions(self) -> None:
        """Subscribe on the real device to all characteristics that can notify."""
        for service in self.mirror.services:
            for char in service.characteristics:
                props = normalize_properties(char.properties)
                if "notify" not in props and "indicate" not in props:
                    continue
                service_uuid = char.service_uuid or service.uuid
                await self.provider.subscribe(
                    service_uuid,
                    char.uuid,
                    True,
                    lambda data, s=service_uuid, u=char.uuid: self.on_real_value(s, u, data),
                )
                print(f"[device] subscribed to notifications on {service_uuid}/{char.uuid}")

    def create_device(self, hci: Any = None) -> Device:
        """Build the Bumble peripheral, including GATT forwarding and connection hooks."""
        device = (
            Device.with_hci(
                self.advertised_name,
                Address(self.peripheral_address),
                hci.source,
                hci.sink,
            )
            if hci is not None
            else Device(self.advertised_name, Address(self.peripheral_address))
        )
        services, self.char_by_key = build_services(self.mirror, self.provider)
        for service in services:
            device.add_service(service)
        self.device = device

        @device.on("connection")
        def on_connection(connection: Any) -> None:
            self._active_connection = connection
            self._mark_activity()
            print(f"[netsim] Android GATT client connected: {connection.peer_address}")

            @connection.once("disconnection")
            def on_disconnection(reason: int) -> None:
                if self._active_connection is connection:
                    self._active_connection = None
                print(f"[netsim] Android GATT client disconnected (reason=0x{reason:02X})")

        return device

    async def disconnect_stale_client(self) -> None:
        while True:
            await asyncio.sleep(5)
            connection = self._active_connection
            if connection is None:
                continue
            idle = time.monotonic() - self._last_activity
            if idle < self.idle_timeout:
                continue
            print(f"[netsim] Android GATT client idle for {idle:.0f}s; disconnecting.")
            try:
                await connection.disconnect()
            except Exception as error:
                print(f"[netsim] stale-client disconnect failed: {error}")

    async def run(self, transport_spec: str) -> None:
        self._real_disconnected = asyncio.Event()
        self.provider.disconnected_callback = self.on_real_disconnect
        await self.start_subscriptions()

        async with await open_transport_or_link(transport_spec) as hci:
            device = self.create_device(hci)
            await device.power_on()
            self._spawn(self.disconnect_stale_client(), critical=True)
            await device.start_advertising(
                advertising_type=AdvertisingType.UNDIRECTED_CONNECTABLE_SCANNABLE,
                own_address_type=OwnAddressType.PUBLIC,
                auto_restart=True,
                advertising_data=self.advertising_data,
                scan_response_data=self.scan_response or None,
            )
            print(f"Advertising on netsim as '{self.advertised_name}' "
                  f"({len(self.mirror.services)} services, "
                  f"{self.mirror.characteristic_count} characteristics).")
            print("Scan for it in the Android app under test. Ctrl+C to stop.")

            await self._real_disconnected.wait()
            for task in list(self._background_tasks):
                task.cancel()
