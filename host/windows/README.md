# Windows Host Bridge

## Status: implemented, Windows hardware not yet validated

This module contains the Windows host-side BLE bridge source: a WinRT (bleak) BLE central that connects to a physical peripheral and re-publishes its advertisement and GATT services as a Bumble peripheral on the Android Emulator's netsim controller.

**Verified here:** 14 unit tests pass on macOS covering netsim port discovery, GATT/advertisement construction, and read/write/notification forwarding with a fake provider and Bumble. CLI argument parsing and the non-Windows guard were also checked.

**Not verified:** execution on an actual Windows PC with a Bluetooth LE radio and a running Android Emulator. Until that is done, treat the Windows BLE path as unvalidated.

```
Physical BLE peripheral (advertising)
        │  Bluetooth LE radio
        ▼
Windows host: bleak -> WinRT Windows.Devices.Bluetooth (GATT central)
        │
        ▼
emuble_windows_bridge (Bumble GATT peripheral)
        │  android-netsim:127.0.0.1:<grpc.port>
        ▼
Android Emulator netsim -> Android app
  EmuBLE.init(this)  -> Environment(applicationId, emulator=true)
  native BluetoothLeScanner / BluetoothGatt -> sees the mirrored device
```

The Android app code does not change: `EmuBLE.init(this)` remains diagnostics only; the mirrored peripheral appears through native Android BLE APIs.

## Requirements

- Windows 10 version 16299 (Fall Creators Update) or Windows 11 with a working Bluetooth LE radio.
- Python 3.10+ (3.11+ recommended) and an Android Emulator with netsim enabled (Android API 31+).
- `bleak` 2.x (PyWinRT `Windows.Devices.Bluetooth` bindings) and `bumble`.

## Setup and use (Windows PowerShell)

```powershell
cd host\windows
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 1. List nearby advertising BLE devices
python -m emuble_windows_bridge scan --scan-timeout 10

# 2. Bridge a specific peripheral into the running Android Emulator
python -m emuble_windows_bridge bridge --name <peripheral-name>
```

You can also pass `--address <Windows BLE address>` to skip scanning, or `--service-uuid <uuid>` to filter scan results. The bridge discovers the emulator's netsim gRPC port from `%TEMP%\netsim.ini` (also checks `TMP`, `TEMP`, and `%LOCALAPPDATA%\Temp`), or you can pin it with `--netsim-transport android-netsim:127.0.0.1:<port>`.

Once the log shows `Advertising on netsim as '<name>' (N services, M characteristics)`, scan and connect from the Android sample app (`samples/android-central`) as usual.

## Unit tests

The pure bridge logic runs without Windows hardware:

```sh
PYTHONPATH=host/windows python -m unittest discover \
  -s host/windows/emuble_windows_bridge/tests -t host/windows -v
```

On Windows PowerShell:

```powershell
$env:PYTHONPATH = "host\windows"
python -m unittest discover -s host\windows\emuble_windows_bridge\tests -t host\windows -v
```

## Limitations

- One WinRT BLE central connection at a time; while connected to the physical peripheral, it generally will not advertise to other centrals.
- GATT read, write (with/without response), notify, and indicate forwarding are implemented. Pairing/bonding, encrypted/authenticated characteristics, descriptors, reliable/prepare writes, extended advertising, and non-ATT L2CAP are not implemented.
- `EmuBLE.init(this)` does not intercept Android Bluetooth APIs. The host bridge works by publishing a virtual controller/peripheral into netsim, not by patching Android or iOS frameworks.
- iOS Simulator cannot use this bridge: Apple lists Bluetooth hardware as unsupported in Simulator, and EmuBLE does not intercept CoreBluetooth.
- Exact emulator, Windows Bluetooth adapter, and peripheral behavior must be validated on the target Windows machine before claiming end-to-end support.

See [`docs/architecture.md`](../../docs/architecture.md) for the separate HCI transport and GATT compatibility paths, and [`host/macos/README.md`](../macos/README.md) for the macOS host status.
