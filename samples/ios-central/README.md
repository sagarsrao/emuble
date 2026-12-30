# iOS Central Sample

## ✅ Implemented and Verified

Swift package sample demonstrating startup initialization via `EmuBLE.initialize()` from the local `EmuBLERuntime` package.

### Build and test (verified)

```sh
cd samples/ios-central
swift test
```

1 XCTest case passes on macOS; startup output:
`EmuBLE.initialize(): bundle=com.apple.dt.xctest.tool simulator=false macOS=true (diagnostics only; no CoreBluetooth interception)`

### Integration

`samples/ios-central/Package.swift` declares:
```swift
dependencies: [
    .package(path: "../../sdk/ios/EmuBLERuntime"),
]
```

`SampleBootstrap.start()` calls `EmuBLE.initialize()` and returns the detected `EmuBLEEnvironment`.

### Limitations

- This sample does not implement CoreBluetooth scanning or a Simulator BLE bridge.
- Apple lists Bluetooth hardware as unsupported in iOS Simulator; EmuBLE does not intercept CoreBluetooth.
