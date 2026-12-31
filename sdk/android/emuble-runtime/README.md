# emuble-runtime (Android)

## ✅ Implemented

Android runtime library providing initialization and environment diagnostics.

**Maven coordinates:** `dev.emuble:emuble-runtime:0.1.0-SNAPSHOT`

### API

```kotlin
object EmuBLE {
    @JvmStatic
    fun init(context: Context): Environment
}

class Environment(
    val applicationId: String,
    val emulator: Boolean,
)
```

`EmuBLE.init(this)` is **diagnostics only**: it does not intercept or replace `BluetoothAdapter`, `BluetoothLeScanner`, or `BluetoothGatt`. Environment detection is implemented in `EnvironmentDetector` (checks `Build.FINGERPRINT`, `Build.MODEL`, `Build.HARDWARE`).

### Integration

```kotlin
// settings.gradle.kts / project build.gradle.kts
repositories {
    mavenLocal()
    google()
    mavenCentral()
}

// app/build.gradle.kts
dependencies {
    implementation("dev.emuble:emuble-runtime:0.1.0-SNAPSHOT")
}

// Application class
class MyApplication : Application() {
    lateinit var emubleEnvironment: Environment
        private set

    override fun onCreate() {
        super.onCreate()
        emubleEnvironment = EmuBLE.init(this)
    }
}
```

### Build, test, publish (verified)

```sh
cd sdk/android/emuble-runtime
./gradlew --offline test publishToMavenLocal
```

- Gradle 8.13 wrapper, AGP 8.13.2, Kotlin 2.2.10, compileSdk 35, minSdk 26.
- 5 JVM unit tests in `EnvironmentDetectorTest` pass.
- Publishes AAR + sources JAR + POM to `~/.m2/repository/dev/emuble/emuble-runtime/0.1.0-SNAPSHOT/`.

### Limitations

- No Bluetooth API interception.
- Does not itself provide a host-side bridge. Discovering physical peripherals in an emulator requires a host bridge (e.g. [`host/windows`](../../host/windows/README.md) source is present but not yet validated on Windows hardware; macOS can use an external CoreBluetooth + Bumble/netsim bridge, not shipped in this repository).
- iOS equivalent: `sdk/ios/EmuBLERuntime`.
