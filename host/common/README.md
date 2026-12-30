# Common Host Components

## 📋 Planned — Not Yet Implemented

Reserved for host-side interfaces and shared coordination usable across operating systems. No common host architecture has been selected or implemented in this repository.

### Intended Responsibilities

- Platform-agnostic `HostController` contract
- Cross-OS BLE abstraction over CoreBluetooth, Windows Bluetooth APIs, and BlueZ D-Bus
- HCI/ATT translation and advertisement reconstruction
- Emulator Netsim `PacketStreamer` transport

### Status

No source code shipped in this directory. See [`host/macos/README.md`](../macos/README.md) for the planned bridge architecture and [`docs/revised-architecture.md`](../../docs/revised-architecture.md) for design directions.
