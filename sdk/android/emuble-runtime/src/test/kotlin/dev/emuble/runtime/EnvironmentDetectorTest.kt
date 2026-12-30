package dev.emuble.runtime

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class EnvironmentDetectorTest {

    @Test
    fun detects_google_sdk_emulator_fingerprint() {
        assertTrue(
            EnvironmentDetector.isEmulator(
                fingerprint = "google/sdk_gphone64_arm64/emu64a:16/ME1A",
                model = "sdk_gphone64_arm64",
                hardware = "ranchu",
            )
        )
    }

    @Test
    fun detects_emulator_model_marker() {
        assertTrue(
            EnvironmentDetector.isEmulator(
                fingerprint = "generic",
                model = "Android Emulator",
            )
        )
    }

    @Test
    fun detects_goldfish_hardware() {
        assertTrue(EnvironmentDetector.isEmulator(fingerprint = "unknown", model = "sdk", hardware = "goldfish"))
    }

    @Test
    fun detects_physical_device_as_not_emulator() {
        assertFalse(
            EnvironmentDetector.isEmulator(
                fingerprint = "samsung/dm1qxx/dm1q:15/AP3A",
                model = "SM-S928B",
                hardware = "dm1q",
            )
        )
    }

    @Test
    fun handles_null_inputs() {
        assertFalse(EnvironmentDetector.isEmulator(null, null))
    }
}
