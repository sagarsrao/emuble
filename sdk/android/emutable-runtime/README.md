# emutable-runtime

## ✅ Implemented

Android runtime coordination layer for selecting supported BLE integration paths and managing lifecycle.

### Key Features

- **`EmuBLE.init(Context)`** — Initialization/diagnostics only
  - Does NOT intercept or replace Android framework Bluetooth classes
  - Runs in `Application.onCreate()` via `EmuBLE.init(this)`
  - Configures environment detection for emulator vs. physical device

- **BLE environment detection**
  - Identifies Android Emulator vs. physical device
  - Routes to appropriate HCI transport (Netsim / PacketStreamer)
  - Safe fallbacks when bridge is unavailable

- **Library fixes (verified)**
  - `OPCODE_LE_SET_RANDOM_ADDRESS` → `STATUS_SUCCESS` (resolves Android `LeAddressManager` permanent pause)
  - Long-lived scanner gating (prevents ~40ms desync on Android scan toggles)
  - Random address rotation stability

### Integration in Your App

```kotlin
class MyApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        EmuBLE.init(this)  // ✅ Initialization only
        // Does NOT replace Android BluetoothLeScanner / BluetoothGatt
    }
}
```

Add to `AndroidManifest.xml` `android:name="MyApplication"`.

### Maven Dependency

```kotlin
dependencies {
    implementation "dev.emutable:emutable-runtime:0.1.0-SNAPSHOT"
}

repositories {
    mavenLocal()  // Installed via `mvn install` or local .m2
}
```

### Verified Behavior (Apple Silicon macOS, Python 3.14.4, Emulator 37.2.12, AVD Pixel_10a API 37)

- Android Emulator opens UWB, Wi-Fi (`packet`), and Bluetooth (`hci_packet`) Netsim streams to the EmuBLE `PacketStreamer` server. Non-Bluetooth streams are drained; Bluetooth HCI traffic is routed to the shim.
- Android's Bluetooth stack initializes to `State: ON` with zero crashes against the EmuBLE HCI shim.
- The app's `BluetoothLeScanner.startScan()` reaches the shim as `LE_SET_SCAN_PARAMETERS` / `LE_SET_SCAN_ENABLE` HCI commands.
- In an elevated local process, `MacOSCoreBluetoothController` discovered real physical BLE peripherals through the Mac's built-in adapter via CoreBluetooth (21 peripherates verified).
- **Not yet verified end-to-end**: physical peripheral advertisements delivered into an Android app's `BluetoothLeScanner` callback, `BluetoothDevice.connectGatt()` against a physical peripheral, GATT read/write/notification delivery on Android. (These require an external host bridge pathway.)

### Current Limitations

- No Android or iOS API interception is assumed or claimed
- HCI controller transport and app-facing GATT compatibility are distinct paths
- CoreBluetooth and WinRT are GATT-level APIs, not raw HCI
- Pairing/bonding/security, extended advertising, arbitrary descriptors, reliable/prepare writes, and non-ATT L2CAP are unsupported and return explicit errors
- iOS Simulator: Apple lists Bluetooth hardware as unsupported

### Roadmap

See `docs/revised-roadmap.md` for incremental milestones beyond 0.1.0-SNAPSHOT.

## 📦 Version 0.1.0-SNAPSHOT

- Initial implementation of `EmuBLE.init(Context)`
- Host controller shim with HCI/ATT translation
- Android Emulator Netsim gRPC `PacketStreamer` endpoint
- HCI unit test suite (36 tests)
- external host bridge integration pathway (requires a host agent + physical peripheral)