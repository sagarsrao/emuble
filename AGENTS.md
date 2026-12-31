# Repository Guidelines

## Project Vision and Current Stage

EmuBLE is an open-source, cross-platform BLE compatibility and bridging framework. It aims to let existing Android and iOS apps communicate with physical and virtual BLE devices in emulators and simulators with minimal integration changes. Preserve existing BLE business logic where technically possible, using transparent integration where supported and compatibility fallbacks elsewhere.

Implemented so far: Android `emuble-runtime` (`EmuBLE.init(Context): Environment`), iOS/macOS `EmuBLERuntime` (`EmuBLE.initialize()`), a buildable Android central sample app, an iOS/macOS Swift package plus Xcode SwiftUI app sample, and Windows host bridge source (`host/windows`, WinRT/bleak -> Bumble/netsim; unit tested with a fake provider, not yet validated on Windows hardware). The app SDKs provide initialization and environment diagnostics only — they do not intercept Bluetooth APIs. Do not present planned or unverified behavior as working functionality, and do not invent architecture, build commands, or configuration that is not present in the repository.

## Intended Developer Experience and Platforms

The Android entry point is `EmuBLE.init(this)` from the app's `Application` class (returns `Environment(applicationId, emulator)`); the iOS entry point is `EmuBLE.initialize()` (returns `EmuBLEEnvironment`). Both are implemented as diagnostics only. Target Android Emulator and iOS Simulator apps, with macOS, Windows, and Linux host support (Windows bridge source is implemented; macOS and Linux host providers remain planned).

Investigate Android Emulator Bluetooth controller integration through Bumble and Android Netsim; macOS CoreBluetooth; Windows Bluetooth APIs; and Linux BlueZ D-Bus. Keep HCI transport and GATT compatibility proxy as separate architectural paths. Plan for BLE Central and Peripheral roles, including scanning, advertising, connections, pairing, bonding, GATT reads and writes, notifications, and indications. Detect capabilities and safely fall back to native BLE on physical devices. Never claim universal interception of Android Bluetooth or iOS CoreBluetooth APIs. Document platform limitations explicitly.

## Engineering Practices

- Use Kotlin for Android SDK components and Swift for iOS SDK components.
- Favor modular, maintainable designs and versioned communication protocols as implementation begins.
- Prioritize security, reliability, and backward compatibility.
- Add unit, integration, and compatibility tests for implemented behavior; do not claim coverage that has not been verified.
- Before changing existing files, understand their purpose. Keep changes small and reviewable, and explain important design decisions.
- Do not create fake implementations or imply that planned integrations have been validated.

## Build, Test, and Contribution Workflow

Established toolchains and verified commands (Apple Silicon macOS; Gradle 8.13 wrapper, AGP 8.13.2, Kotlin 2.2.10, compileSdk 35, minSdk 26; Swift 5.9 package tools):

```sh
# Android runtime library: unit tests + publish 0.1.0-SNAPSHOT to mavenLocal()
cd sdk/android/emuble-runtime
./gradlew --offline test publishToMavenLocal

# Android central sample: unit tests + debug APK + install
cd samples/android-central
./gradlew --offline :app:testDebugUnitTest :app:assembleDebug
./gradlew --offline :app:installDebug

# iOS/macOS runtime package
cd sdk/ios/EmuBLERuntime
swift test

# iOS central sample (Swift package + Xcode iOS app)
cd samples/ios-central
swift test
xcodebuild -project EmuBLECentralSampleApp.xcodeproj -scheme EmuBLECentralSampleApp -sdk iphonesimulator -configuration Debug build

# Windows host bridge: 14 unit tests (Python with bumble; fake BLE provider)
PYTHONPATH=host/windows python -m unittest discover \
  -s host/windows/emuble_windows_bridge/tests -t host/windows -v
```

Android sample depends on `dev.emuble:emuble-runtime:0.1.0-SNAPSHOT` via `mavenLocal()`, with a Gradle `includeBuild` substitution for out-of-the-box builds from the repo. Commit messages use conventional prefixes (`feat:`, `docs:`, `chore:`). Contributions should describe the change, validation performed, and relevant platform limitations; include screenshots only when a visual change makes them useful.
