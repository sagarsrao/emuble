package dev.emuble.sample

import org.junit.Assert.assertEquals
import org.junit.Test

class ScanFormatterTest {
    @Test
    fun formats_device_name_address_and_rssi() {
        assertEquals(
            "Demo Device [AA:BB:CC:DD:EE:FF] RSSI=-42 dBm",
            ScanFormatter.format("Demo Device", "AA:BB:CC:DD:EE:FF", -42),
        )
    }
}
