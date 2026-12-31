import asyncio
import unittest

from bumble.core import AdvertisingData

from emuble_windows_bridge.mirror import (
    MAX_AD_PACKET_LEN,
    build_advertising,
    build_services,
    gatt_shape,
    normalize_properties,
    permissions_from,
    properties_from,
    route_key,
)
from emuble_windows_bridge.model import (
    CharacteristicSpec,
    DeviceMirror,
    DiscoveredDevice,
    ServiceSpec,
)


class FakeProvider:
    def __init__(self):
        self.reads = []
        self.writes = []

    async def read(self, service_uuid, characteristic_uuid):
        self.reads.append((service_uuid, characteristic_uuid))
        return b"\x01\x02"

    async def write(self, service_uuid, characteristic_uuid, value, with_response):
        self.writes.append((service_uuid, characteristic_uuid, bytes(value), with_response))


def make_mirror(**device_kwargs):
    specs = (
        ServiceSpec(
            uuid="180F",
            characteristics=(
                CharacteristicSpec(
                    uuid="2A19",
                    service_uuid="180F",
                    properties=("read", "notify"),
                ),
                CharacteristicSpec(
                    uuid="2A20",
                    service_uuid="180F",
                    properties=("write", "writeNR"),
                ),
            ),
        ),
    )
    return DeviceMirror(
        device=DiscoveredDevice(address="AA:BB:CC:DD:EE:FF", **device_kwargs),
        services=specs,
    )


class PropertyMappingTests(unittest.TestCase):
    def test_normalizes_bleak_property_names(self):
        self.assertEqual(
            ("read", "write", "writeNR", "notify", "indicate"),
            normalize_properties(
                ["notify", "write-without-response", "INDICATE", "read", "write", "bogus"]
            ),
        )

    def test_bumble_flags(self):
        self.assertEqual(0x02 | 0x08 | 0x04 | 0x10 | 0x20, properties_from(
            ("read", "write", "writeNR", "notify", "indicate")
        ))
        self.assertEqual(0x01 | 0x02, permissions_from(("read", "writeNR")))
        self.assertEqual(0, permissions_from(("notify", "indicate")))
        self.assertEqual("service/char", route_key("SERVICE", "CHAR"))
        self.assertEqual("char", route_key(None, "CHAR"))


class AdvertisingTests(unittest.TestCase):
    def test_name_and_manufacturer_data_fit_in_main_packet(self):
        mirror = make_mirror(
            local_name="Test Peripheral",
            manufacturer_data={0x024D: bytes.fromhex("0102AABB")},
        )
        adv, scan, name = build_advertising(mirror)
        self.assertEqual("Test Peripheral", name)
        self.assertLessEqual(len(adv), MAX_AD_PACKET_LEN)
        self.assertIsNone(scan)
        parsed = bytes(AdvertisingData.from_bytes(adv))
        self.assertIn(b"Test Peripheral", parsed)
        self.assertIn(bytes.fromhex("4D020102AABB"), parsed)

    def test_large_advertisement_spills_to_scan_response(self):
        adv, scan, name = build_advertising(
            name="A" * 40,
            manufacturer_data={0x024D: bytes(range(24))},
            service_data={"FE95": b"\x01\x02\x03\x04"},
            service_uuids=["0000FE95-0000-1000-8000-00805F9B34FB"],
        )
        self.assertLessEqual(len(adv), MAX_AD_PACKET_LEN)
        self.assertIsNotNone(scan)
        self.assertLessEqual(len(scan), MAX_AD_PACKET_LEN)
        self.assertEqual(29, len(name))

    def test_service_data_and_uuids_are_encoded(self):
        adv, scan, _ = build_advertising(
            name="DEV",
            service_data={"0000FE95-0000-1000-8000-00805F9B34FB": b"\xaa"},
            service_uuids=["0000180F-0000-1000-8000-00805F9B34FB"],
        )
        combined = adv + (scan or b"")
        self.assertIn(bytes.fromhex("95FEAA"), combined)
        # 128-bit UUIDs are encoded in little-endian (over-the-air) order in AD structures.
        self.assertIn(bytes.fromhex("FB349B5F80000080001000000F180000"), combined)


class BuildServicesTests(unittest.TestCase):
    def test_reads_and_writes_forward_to_provider(self):
        provider = FakeProvider()
        mirror = make_mirror()
        services, char_by_key = build_services(mirror, provider)
        self.assertEqual(1, len(services))
        self.assertIn("180f/2a19", char_by_key)
        read_result = asyncio.run(char_by_key["180f/2a19"].value.read(None))
        self.assertEqual(b"\x01\x02", read_result)
        self.assertEqual([("180F", "2A19")], provider.reads)

        asyncio.run(char_by_key["180f/2a20"].value.write(None, b"\xde\xad"))
        self.assertEqual([("180F", "2A20", b"\xde\xad", True)], provider.writes)

    def test_gatt_shape_detects_changes(self):
        first = make_mirror()
        self.assertEqual(gatt_shape(first), gatt_shape(make_mirror()))
        changed = DeviceMirror(
            device=first.device,
            services=first.services[:1]
            + (
                ServiceSpec(
                    uuid="180F",
                    characteristics=(
                        CharacteristicSpec("2A19", "180F", ("read",)),
                        CharacteristicSpec("2A20", "180F", ("write",)),
                    ),
                ),
            ),
        )
        self.assertNotEqual(gatt_shape(first), gatt_shape(changed))


if __name__ == "__main__":
    unittest.main()
