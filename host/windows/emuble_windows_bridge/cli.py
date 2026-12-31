"""Command-line entry point for the Windows BLE -> Android Emulator netsim bridge."""

from __future__ import annotations

import argparse
import asyncio
import sys

from .bridge import NetsimBridge
from .model import DiscoveredDevice
from .netsim import resolve_netsim_transport
from .provider import BleakWindowsProvider, WinRTUnavailableError


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--name", help="Match a peripheral's advertised/local name (case-insensitive)")
    common.add_argument("--address", help="Windows Bluetooth LE device address (skip scanning)")
    common.add_argument("--service-uuid", help="Only scan for devices advertising this service UUID")
    common.add_argument("--scan-timeout", type=float, default=10.0, help="Scan duration in seconds")

    parser = argparse.ArgumentParser(
        prog="emuble-windows-bridge",
        description="Mirror a physical BLE peripheral into Android Emulator netsim on Windows.",
    )
    parser.set_defaults(command="bridge")
    subparsers = parser.add_subparsers(dest="command")

    scan_parser = subparsers.add_parser(
        "scan", parents=[common], help="List nearby BLE advertisements"
    )
    scan_parser.set_defaults(command="scan")

    bridge_parser = subparsers.add_parser(
        "bridge", parents=[common], help="Bridge a peripheral into netsim (default)"
    )
    bridge_parser.add_argument(
        "--netsim-transport",
        help="Bumble transport spec, e.g. android-netsim:127.0.0.1:49876 "
             "(default: discover grpc.port from netsim.ini)",
    )
    bridge_parser.add_argument(
        "--connect-timeout", type=float, default=30.0, help="WinRT GATT connection timeout"
    )
    bridge_parser.add_argument(
        "--idle-timeout",
        type=float,
        default=120.0,
        help="Disconnect an idle Android GATT client after this many seconds",
    )
    return parser


def _print_devices(devices: list[DiscoveredDevice]) -> None:
    for index, device in enumerate(devices, start=1):
        rssi = f" RSSI={device.rssi}" if device.rssi is not None else ""
        mfg = ", ".join(f"{cid}:{data.hex(' ')}" for cid, data in device.manufacturer_data.items())
        print(f"{index}. {device.display_name} [{device.address}]{rssi}"
              + (f" manufacturer={mfg}" if mfg else ""))


async def _select_target(args: argparse.Namespace) -> DiscoveredDevice:
    if args.address:
        return DiscoveredDevice(address=args.address, name=args.name or args.address)

    print(f"[scan] watching for BLE advertisements ({args.scan_timeout:g}s)...")
    devices = await BleakWindowsProvider.discover(
        timeout=args.scan_timeout,
        name=args.name,
        service_uuid=args.service_uuid,
    )
    if not devices:
        print("No matching BLE devices found. Check that Bluetooth is on and the peripheral "
              "is advertising; then retry or pass --address.")
        raise SystemExit(1)
    _print_devices(devices)
    if len(devices) > 1:
        print("Multiple devices matched. Re-run with --address or a more specific --name.")
        raise SystemExit(1)
    return devices[0]


async def _async_main(args: argparse.Namespace) -> int:
    if args.command == "scan":
        devices = await BleakWindowsProvider.discover(
            timeout=args.scan_timeout,
            name=args.name,
            service_uuid=args.service_uuid,
        )
        if not devices:
            print("No BLE devices found. Check that Bluetooth is on and the peripheral is advertising.")
        else:
            _print_devices(devices)
        return 0

    target = await _select_target(args)
    provider = BleakWindowsProvider(timeout=args.connect_timeout)
    print(f"[device] connecting to {target.display_name} [{target.address}]...")
    mirror = await provider.connect(target)
    print(f"[device] connected: {len(mirror.services)} services, "
          f"{mirror.characteristic_count} characteristics.")
    transport = resolve_netsim_transport(args.netsim_transport)
    print(f"[netsim] transport: {transport}")
    bridge = NetsimBridge(provider, mirror, idle_timeout=args.idle_timeout)
    try:
        await bridge.run(transport)
    finally:
        await provider.close()
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return asyncio.run(_async_main(args))
    except WinRTUnavailableError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nStopped.")
        return 0
