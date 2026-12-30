# iOS SDK

## Modules

| Module | Status | Description |
|---|---|---|
| [`EmuBLERuntime`](EmuBLERuntime/README.md) | ✅ Implemented | `EmuBLE.initialize() -> EmuBLEEnvironment` — initialization and simulator/host detection. Swift Package. Does NOT intercept CoreBluetooth. |
| [`EmuBLECore`](EmuBLECore/README.md) | 📝 Planned | Shared Swift types and capability reporting. |
| [`EmuBLECompat`](EmuBLECompat/README.md) | 📝 Planned | GATT compatibility proxy path (no universal CoreBluetooth interception). |

## Quick start

```swift
import EmuBLERuntime

@main
struct MyApp: App {
    init() { EmuBLE.initialize() }
}
```

Add the local package dependency:
```swift
.package(path: "path/to/EmuBLE/sdk/ios/EmuBLERuntime")
```

Verify:
```sh
cd sdk/ios/EmuBLERuntime && swift test
```

See [`samples/ios-central`](../../samples/ios-central/README.md) for a sample consumer package.

## Limitations

Apple lists Bluetooth hardware as unsupported in iOS Simulator. No Simulator BLE bridge or CoreBluetooth interception is implemented.
