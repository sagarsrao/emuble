package dev.emuble.runtime

import android.content.Context
import android.os.Build

/** Android entry point for EmuBLE's emulator-side physical BLE bridge integration. */
object EmuBLE {
    /**
     * Initialize the library and return where BLE traffic is handled.
     *
     * The library deliberately does not replace Android Bluetooth framework objects.
     * On an emulator, a host-side bridge (MacPhone / Bumble / Netsim) provides the
     * mirrored peripheral to Android's native stack. On physical Android devices,
     * native BLE behavior is unchanged.
     */
    @JvmStatic
    fun init(context: Context): Environment {
        val appContext = context.applicationContext
        val isEmulator = EnvironmentDetector.isEmulator(
            fingerprint = Build.FINGERPRINT,
            model = Build.MODEL,
            manufacturer = Build.MANUFACTURER,
            hardware = Build.HARDWARE,
        )
        return Environment(appContext.packageName, isEmulator)
    }
}

class Environment internal constructor(
    val applicationId: String,
    val emulator: Boolean,
)
