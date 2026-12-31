# iOS Central Sample

## ✅ Implemented and Verified

Two complementary samples:

1. **Xcode iOS app**: `EmuBLECentralSampleApp.xcodeproj` — SwiftUI app demonstrating startup `EmuBLE.initialize()`, on-screen environment diagnostics, native `CoreBluetooth` (`CBCentralManager`) scanning with permission handling, and local Swift package dependency on `EmuBLERuntime`.
2. **Swift package**: `Package.swift` / `SampleBootstrap.swift` — testable startup integration for SwiftPM consumers.

### Xcode iOS app (verified)

Open `EmuBLECentralSampleApp.xcodeproj` in Xcode and run on an iOS Simulator, or build from the command line:

```sh
cd samples/ios-central
xcodebuild -project EmuBLECentralSampleApp.xcodeproj -scheme EmuBLECentralSampleApp \
  -sdk iphonesimulator -configuration Debug build
```

The app depends on the local package at `../../sdk/ios/EmuBLERuntime` (`XCLocalSwiftPackageReference`) and calls `EmuBLE.initialize()` in `EmuBLECentralSampleApp.swift`. Verified on iPhone 17 / iOS 27.3 Simulator:

```
EmuBLE.initialize(): bundle=dev.emuble.sample.ios simulator=true macOS=false
```

The UI displays `bundleIdentifier`, `isSimulator`, and `isMacOS`, a button to re-run `initialize()`, and a **Start Scan** / **Stop Scan** button that uses native `CoreBluetooth`. `Info.plist` declares `NSBluetoothAlwaysUsageDescription`. On iOS Simulator, `CBCentralManager` reports unsupported Bluetooth hardware and the app displays that message instead of fake devices. On a physical iOS device, tapping **Start Scan** lists nearby BLE peripherals by name, UUID, and RSSI.

### Swift package sample (verified)

```sh
cd samples/ios-central
swift test
```

1 XCTest case passes on macOS; startup output:
`EmuBLE.initialize(): bundle=com.apple.dt.xctest.tool simulator=false macOS=true (diagnostics only; no CoreBluetooth interception)`

`samples/ios-central/Package.swift` declares:
```swift
dependencies: [
    .package(path: "../../sdk/ios/EmuBLERuntime"),
]
```

`SampleBootstrap.start()` calls `EmuBLE.initialize()` and returns the detected `EmuBLEEnvironment`.

### Limitations

- Neither sample implements an iOS Simulator BLE bridge; EmuBLE does not intercept CoreBluetooth.
- Apple lists Bluetooth hardware as unsupported in iOS Simulator, so CoreBluetooth scanning will report that limitation there.
- Real BLE scanning/connection works only on a physical iOS device using CoreBluetooth (and requires the peripheral to be advertising).
