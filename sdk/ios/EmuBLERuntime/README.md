# EmuBLERuntime (iOS / macOS Swift Package)

## ✅ Implemented

Swift package providing `EmuBLE.initialize()` initialization and environment diagnostics.

### API

```swift
public struct EmuBLEEnvironment: Equatable, Sendable {
    public let bundleIdentifier: String
    public let isSimulator: Bool
    public let isMacOS: Bool
}

public enum EmuBLE {
    @discardableResult
    public static func initialize() -> EmuBLEEnvironment
    public static var environment: EmuBLEEnvironment? { get }
    public static func detectEnvironment(bundleIdentifier: String) -> EmuBLEEnvironment
}
```

`initialize()` performs diagnostics only. It does **not** intercept or replace `CBCentralManager` or any other CoreBluetooth class.

### Integration

```swift
// Package.swift
dependencies: [
    .package(path: "path/to/EmuBLE/sdk/ios/EmuBLERuntime"),
],
targets: [
    .target(name: "MyApp", dependencies: [
        .product(name: "EmuBLERuntime", package: "EmuBLERuntime"),
    ]),
]
```

```swift
import EmuBLERuntime

@main
struct MyApp: App {
    init() {
        EmuBLE.initialize()
    }
}
```

### Build and test (verified)

```sh
cd sdk/ios/EmuBLERuntime
swift test
```

3 XCTest cases pass on macOS (arm64e-apple-macos14.0).

### Limitations

- Apple lists Bluetooth hardware as unsupported in iOS Simulator.
- A future Simulator bridge would require a macOS host-side BLE agent and an app-to-agent channel; not implemented.
