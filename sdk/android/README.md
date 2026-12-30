# Android SDK

## Modules

| Module | Status | Description |
|---|---|---|
| [`emuble-runtime`](emuble-runtime/README.md) | ✅ Implemented | `EmuBLE.init(Context): Environment` — initialization and emulator detection; publishes `dev.emuble:emuble-runtime:0.1.0-SNAPSHOT`. Does NOT intercept Android Bluetooth APIs. |
| [`emuble-core`](emuble-core/README.md) | 📝 Planned | Shared types, capability reporting, stable app-facing contracts. |
| [`emuble-hci`](emuble-hci/README.md) | 📝 Planned | Android HCI transport integration for emulator controller communication. |
| [`emuble-compat`](emuble-compat/README.md) | 📝 Planned | GATT compatibility proxy path for adapting supported interactions; no universal Bluetooth API interception. |

## Quick start

```kotlin
// Application class
class MyApplication : Application() {
    lateinit var emubleEnvironment: Environment
        private set

    override fun onCreate() {
        super.onCreate()
        emubleEnvironment = EmuBLE.init(this)
    }
}

// build.gradle.kts
repositories { mavenLocal(); google(); mavenCentral() }
dependencies { implementation("dev.emuble:emuble-runtime:0.1.0-SNAPSHOT") }
```

Build and publish locally:
```sh
cd sdk/android/emuble-runtime && ./gradlew --offline test publishToMavenLocal
```

See [`samples/android-central`](../../samples/android-central/README.md) for a complete buildable consumer app.
