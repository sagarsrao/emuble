# macOS Host

## 📋 Planned — Host Bridge Source Not Shipped

This directory documents the intended macOS host-side BLE bridge architecture. **No host controller or bridge source code is included in this repository yet.**

### Planned Architecture

```
Physical BLE peripheral
    │ (macOS CoreBluetooth)
    ▼
macOS host agent (e.g. MacPhone)
    │ (authenticated localhost socket)
    ▼
Host controller: HCI/ATT shim + Android Emulator Netsim PacketStreamer
    │ (gRPC)
    ▼
Android Emulator Bluetooth stack
    │
    ▼
Android app's native BluetoothLeScanner / BluetoothGatt
```

### Intended Capabilities

- Access the Mac's built-in BLE adapter through CoreBluetooth
- Mirror a physical peripheral's GATT services and advertisements into Android Emulator
- Route HCI/ATT traffic through the emulator's Netsim `PacketStreamer`
- Discover physical peripherals from an app using standard Android BLE APIs

### Current Status

- ✅ Android initialization library (`sdk/android/emuble-runtime`) implemented and verified
- ✅ iOS/macOS initialization package (`sdk/ios/EmuBLERuntime`) implemented and verified
- 📝 macOS host bridge source: **not yet added to this repository**
- 📝 End-to-end physical peripheral discovery through a host bridge: **not verified in this repository**

### Related

- `host/controller/` (planned): shared `HostController` contract, HCI shim, Netsim transport
- `host/macos/` (planned): CoreBluetooth host provider and bridge
- `samples/android-central/README.md`: native Android BLE sample consumer
