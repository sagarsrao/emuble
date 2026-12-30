package dev.emuble.runtime

/**
 * Emulator detection heuristics used by [EmuBLE.init].
 *
 * Diagnostics only: EmuBLE does not intercept Android Bluetooth framework APIs.
 */
object EnvironmentDetector {

    fun isEmulator(
        fingerprint: String?,
        model: String?,
        manufacturer: String? = null,
        hardware: String? = null,
    ): Boolean {
        val fp = fingerprint.orEmpty()
        return fp.startsWith("google/sdk_gphone") ||
            fp.startsWith("generic") ||
            model.orEmpty().contains("Emulator", ignoreCase = true) ||
            hardware.orEmpty().contains("ranchu", ignoreCase = true) ||
            hardware.orEmpty().contains("goldfish", ignoreCase = true)
    }
}
