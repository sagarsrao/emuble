import asyncio
import unittest
from unittest.mock import patch

from emuble_windows_bridge.bridge import NetsimBridge
from emuble_windows_bridge.model import (
    CharacteristicSpec,
    DeviceMirror,
    DiscoveredDevice,
    ServiceSpec,
)


class FakeProvider:
    def __init__(self):
        self.connected = True
        self.disconnected_callback = None
        self.reads = []
        self.writes = []
        self.subscriptions = []

    async def read(self, service_uuid, characteristic_uuid):
        self.reads.append((service_uuid, characteristic_uuid))
        return b"\xaa"

    async def write(self, service_uuid, characteristic_uuid, value, with_response):
        self.writes.append((service_uuid, characteristic_uuid, bytes(value), with_response))

    async def subscribe(self, service_uuid, characteristic_uuid, enabled, on_value):
        self.subscriptions.append((service_uuid, characteristic_uuid, enabled, on_value))

    async def close(self):
        self.connected = False


class FakeConnection:
    def __init__(self, peer_address="11:22:33:44:55:66"):
        self.peer_address = peer_address
        self.disconnect_callbacks = []
        self.disconnected = False

    def once(self, event, callback=None):
        if callback is not None:
            if event == "disconnection":
                self.disconnect_callbacks.append(callback)
            return None

        def register(fn):
            if event == "disconnection":
                self.disconnect_callbacks.append(fn)
            return fn

        return register

    async def disconnect(self):
        self.disconnected = True
        for callback in self.disconnect_callbacks:
            callback(0x13)


def make_bridge():
    specs = (
        ServiceSpec(
            uuid="180F",
            characteristics=(
                CharacteristicSpec("2A19", "180F", ("read", "write", "notify")),
            ),
        ),
    )
    mirror = DeviceMirror(
        device=DiscoveredDevice(
            address="AA:BB:CC:DD:EE:FF",
            local_name="Test Peripheral",
            manufacturer_data={0x024D: b"\x01\x02"},
        ),
        services=specs,
    )
    provider = FakeProvider()
    return provider, NetsimBridge(provider, mirror)


class NetsimBridgeTests(unittest.TestCase):
    def test_create_device_forwards_gatt_operations(self):
        provider, bridge = make_bridge()
        device = bridge.create_device()
        conn = FakeConnection()
        device.emit("connection", conn)
        self.assertIs(conn, bridge._active_connection)

        char = bridge.char_by_key["180f/2a19"]
        self.assertEqual(b"\xaa", asyncio.run(char.value.read(conn)))
        self.assertEqual([("180F", "2A19")], provider.reads)

        asyncio.run(char.value.write(conn, b"\xbe\xef"))
        self.assertEqual([("180F", "2A19", b"\xbe\xef", True)], provider.writes)

        conn.disconnect_callbacks[0](0x13)
        self.assertIsNone(bridge._active_connection)

    def test_real_notification_reaches_bumble_subscribers(self):
        provider, bridge = make_bridge()
        device = bridge.create_device()
        asyncio.run(bridge.start_subscriptions())
        self.assertEqual(1, len(provider.subscriptions))
        service_uuid, char_uuid, enabled, on_value = provider.subscriptions[0]
        self.assertEqual(("180F", "2A19", True), (service_uuid, char_uuid, enabled))

        characteristic = bridge.char_by_key["180f/2a19"]
        calls = []
        with patch.object(device, "notify_subscribers", lambda *args, **kwargs: calls.append((args, kwargs))):
            on_value(b"\x11\x22")
        self.assertEqual([((characteristic,), {"value": b"\x11\x22"})], calls)

    def test_real_disconnect_sets_stop_event(self):
        provider, bridge = make_bridge()
        bridge._real_disconnected = asyncio.Event()
        provider.disconnected_callback = bridge.on_real_disconnect
        provider.disconnected_callback()
        self.assertTrue(bridge._real_disconnected.is_set())


if __name__ == "__main__":
    unittest.main()
