# Android Central Sample

## ✅ Implemented and Verified

Buildable Kotlin Android sample app demonstrating:
- `EmuBLE.init(this)` in `EmuBLESampleApplication.onCreate()`
- Dependency on `dev.emuble:emuble-runtime:0.1.0-SNAPSHOT` via `mavenLocal()` with Gradle composite build substitution
- Native Android `BluetoothLeScanner` scanning with runtime permission handling

### Build, test, install (verified)

```sh
cd samples/android-central
./gradlew --offline :app:testDebugUnitTest :app:assembleDebug
./gradlew --offline :app:installDebug
adb shell am start -n dev.emuble.sample/.MainActivity
```

Verified on `Pixel_10a` (API 37):
- Installs and launches without crashes.
- UI shows `EmuBLE.init(this) -> Environment(applicationId=dev.emuble.sample, emulator=true)`.
- With Bluetooth unavailable, tapping "Start Scan" displays `BLE scanner unavailable on this device`.

### Dependency configuration

```kotlin
// settings.gradle.kts
dependencyResolutionManagement {
    repositories {
        mavenLocal()
        google()
        mavenCentral()
    }
}
includeBuild("../../sdk/android/emuble-runtime") // comment out to consume mavenLocal AAR

// app/build.gradle.kts
dependencies {
    implementation("dev.emuble:emuble-runtime:0.1.0-SNAPSHOT")
}
```

### Expected behavior without a host bridge

When no host-side BLE bridge is connected to the emulator, `BluetoothLeScanner` reports zero devices. This is expected: EmuBLE initialization does not itself emit advertisements. To mirror a physical peripheral into the emulator, run a host bridge (Windows bridge source: [`host/windows`](../../host/windows/README.md), not yet validated on Windows hardware; macOS can use an external CoreBluetooth + Bumble/netsim bridge).

### Permissions

`BLUETOOTH_SCAN`, `BLUETOOTH_CONNECT` (Android 12+), `ACCESS_FINE_LOCATION` (older versions) are declared in `AndroidManifest.xml` and requested at runtime when scanning.
