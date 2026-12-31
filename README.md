# EmuBLE

EmuBLE is an open-source BLE compatibility and developer testing framework. Its goal is to help existing Android and iOS apps communicate with physical and virtual BLE devices in emulators and simulators with minimal integration changes.

**Current implementation scope:** app-facing initialization and environment detection libraries for Android and iOS, buildable sample apps, and Windows host bridge source ([`host/windows`](host/windows/README.md); unit tested with a fake provider, not yet validated on Windows hardware). EmuBLE does **not** intercept or replace Android Bluetooth or iOS CoreBluetooth framework APIs. Longer-term product modules (**BLE Device Lab**, **BLE Inspector**, **BLE Automation Engine**, **Hardware-in-the-Loop Testing**, **Test Reports and Diagnostics**) are goals, not available features. See [product scope](docs/product-scope.md), [revised architecture](docs/revised-architecture.md), and [roadmap](docs/revised-roadmap.md).

## Get the source

```sh
git clone https://github.com/sagarsrao/emuble.git
cd emuble
```

Clone the full workspace before building: the Android sample uses a Gradle `includeBuild` path to `../../sdk/android/emuble-runtime`, and the iOS sample references the local Swift package at `../../sdk/ios/EmuBLERuntime`.

## Implemented source code

| Module | Language | What it does |
|---|---|---|
| [`sdk/android/emuble-runtime`](sdk/android/emuble-runtime/README.md) | Kotlin / Android | `EmuBLE.init(Context): Environment` — initialization + emulator detection. Publishes `dev.emuble:emuble-runtime:0.1.0-SNAPSHOT` to `mavenLocal()`. |
| [`samples/android-central`](samples/android-central/README.md) | Kotlin / Android | Sample app that calls `EmuBLE.init(this)` in `Application.onCreate()` and performs native `BluetoothLeScanner` scanning. |
| [`sdk/ios/EmuBLERuntime`](sdk/ios/EmuBLERuntime/README.md) | Swift | `EmuBLE.initialize() -> EmuBLEEnvironment` — initialization + simulator/host detection. Swift Package. |
| [`samples/ios-central`](samples/ios-central/README.md) | Swift / SwiftUI | Xcode iOS app + Swift package sample calling `EmuBLE.initialize()` at startup. |

[`host/windows`](host/windows/README.md) contains the Windows host bridge source. Other directories (`host/macos`, `host/linux`, `host/common`, `protocol/`, `virtual-devices/`, `tests/`, `sdk/android/emuble-core`, `sdk/android/emuble-hci`, `sdk/android/emuble-compat`, `sdk/ios/EmuBLECore`, `sdk/ios/EmuBLECompat`) are architecture and planning placeholders; see their READMEs for status.

## Android integration

### 1. Add the dependency

```kotlin
// settings.gradle.kts or project build.gradle.kts
repositories {
    mavenLocal()  // dev.emuble:emuble-runtime:0.1.0-SNAPSHOT
    google()
    mavenCentral()
}

// app/build.gradle.kts
dependencies {
    implementation("dev.emuble:emuble-runtime:0.1.0-SNAPSHOT")
}
```

To build the library from source into your local Maven repository:

```sh
cd sdk/android/emuble-runtime
./gradlew publishToMavenLocal
```

The Android sample also uses Gradle composite build (`includeBuild`) so it compiles against the in-repo library source out of the box.

### 2. Initialize in your `Application`

```kotlin
class MyApplication : Application() {
    private lateinit var emubleEnvironment: Environment

    override fun onCreate() {
        super.onCreate()
        emubleEnvironment = EmuBLE.init(this)
        // Environment(applicationId: String, emulator: Boolean)
    }
}
```

Declare `android:name=".MyApplication"` in `AndroidManifest.xml`.

### 3. Keep using native Bluetooth APIs

```kotlin
val scanner = BluetoothAdapter.getDefaultAdapter()?.bluetoothLeScanner
scanner?.startScan(null, scanSettings, scanCallback)
```

EmuBLE does **not** replace `BluetoothLeScanner` or `BluetoothGatt`. Scanning requires standard Bluetooth permissions (`BLUETOOTH_SCAN`, `BLUETOOTH_CONNECT` on Android 12+, `ACCESS_FINE_LOCATION` on older versions).

### 4. Physical peripherals in the emulator

Discovering physical BLE peripherals inside Android Emulator requires a host-side bridge that mirrors peripherals into the emulator's Bluetooth stack. Without such a bridge, `BluetoothLeScanner` reports zero results — this is expected. On macOS, an external host bridge using CoreBluetooth + Bumble/netsim (not shipped in this repository; see [host/macos/README.md](host/macos/README.md)) can be used. Windows host bridge source is available in [host/windows/README.md](host/windows/README.md), but it has **not** been validated on Windows hardware.

## iOS integration

```swift
import EmuBLERuntime

@main
struct MyApp: App {
    init() {
        let env = EmuBLE.initialize()
        // EmuBLEEnvironment(bundleIdentifier, isSimulator, isMacOS)
    }
}
```

Add the package dependency in `Package.swift`:

```swift
dependencies: [
    .package(path: "path/to/EmuBLE/sdk/ios/EmuBLERuntime"),
],
targets: [
    .target(name: "MyApp", dependencies: [
        .product(name: "EmuBLERuntime", package: "EmuBLERuntime"),
    ]),
]
```

**Limitations:** `EmuBLE.initialize()` is diagnostics only. It does not intercept CoreBluetooth, and Apple lists Bluetooth hardware as unsupported in iOS Simulator.

## Verified build and test commands

Verified on Apple Silicon macOS (Python 3.14.4, Android SDK platforms 34–37, Android Emulator 37, Gradle 8.13, AGP 8.13.2, Kotlin 2.2.10, Swift 5.9 / Xcode toolchain):

```sh
# Android library: 5 JVM unit tests + publish snapshot to mavenLocal()
cd sdk/android/emuble-runtime
./gradlew --offline test publishToMavenLocal

# Android sample: 1 JVM unit test + debug APK
cd samples/android-central
./gradlew --offline :app:testDebugUnitTest :app:assembleDebug
./gradlew --offline :app:installDebug

# iOS runtime: 3 XCTest cases
cd sdk/ios/EmuBLERuntime
swift test

# iOS sample: 1 XCTest case
cd samples/ios-central
swift test

# Windows host bridge: 14 unit tests (Python with bumble; fake BLE provider)
PYTHONPATH=host/windows python -m unittest discover \
  -s host/windows/emuble_windows_bridge/tests -t host/windows -v
```

### Verified on Android Emulator (`Pixel_10a`, API 37)

- `dev.emuble.sample` installs and launches without crashes.
- `EmuBLE.init(this)` returns `Environment(applicationId=dev.emuble.sample, emulator=true)`.
- With Bluetooth off/uninitialized, the sample's scan button handles the unavailable scanner gracefully.
- End-to-end discovery of physical peripherals inside the emulator has **not** been verified in this repository (no host bridge source shipped here).

### Not yet verified

- Physical peripheral advertisements delivered into an Android app's `BluetoothLeScanner` callback.
- `BluetoothDevice.connectGatt()` against a physical peripheral via a host bridge.
- GATT read/write/notification delivery on Android.
- Windows host bridge on a Windows PC with BLE hardware and a running Android Emulator; Linux host BLE provider (not implemented).

## Platform strategy and limitations

1. Android-first MVP: initialization/diagnostics library + native BLE sample app; macOS host bridge path planned.
2. Windows host bridge source is implemented (WinRT/bleak -> Bumble/netsim) but not yet validated on Windows hardware; the Linux host provider is planned.
3. HCI controller transport and app-facing GATT compatibility are distinct paths; no universal interception of Android Bluetooth or iOS CoreBluetooth APIs is assumed or claimed.
4. Pairing/bonding/security, extended advertising, arbitrary descriptors, reliable/prepare writes, and non-ATT L2CAP are out of scope for the current implementation.

## Repository map

- `docs/`: product scope, architecture, integration research, roadmap.
- `sdk/`: app-facing Android/iOS libraries (`emuble-runtime`, `EmuBLERuntime` implemented; other modules planned).
- `host/`: host provider architecture and platform implementations (`host/windows` bridge source present; other platforms are planning placeholders).
- `protocol/`: versioned protocol research and PoC profile.
- `virtual-devices/`, `samples/`, `tests/`: virtual fixtures, sample apps (`android-central`, `ios-central` implemented), and validation areas.

## License

EmuBLE is distributed under the Apache License 2.0. See [LICENSE](LICENSE).
