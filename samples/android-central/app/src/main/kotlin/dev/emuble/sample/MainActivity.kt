package dev.emuble.sample

import android.Manifest
import android.bluetooth.BluetoothAdapter
import android.bluetooth.le.ScanCallback
import android.bluetooth.le.ScanResult
import android.bluetooth.le.ScanSettings
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.widget.Button
import android.widget.TextView

/**
 * Minimal BLE Central sample using standard Android APIs plus EmuBLE diagnostics.
 *
 * To discover physical peripherals in an emulator, an external host-side bridge
 * (e.g. a host BLE controller publishing to Android Emulator netsim) must be active.
 * Without such a bridge, zero scan results is expected.
 */
class MainActivity : android.app.Activity() {

    private lateinit var statusText: TextView
    private lateinit var resultsText: TextView
    private lateinit var scanButton: Button

    private val foundDevices = LinkedHashMap<String, String>()
    private var scanning = false

    private val scanner = BluetoothAdapter.getDefaultAdapter()?.bluetoothLeScanner

    private val scanCallback = object : ScanCallback() {
        override fun onScanResult(callbackType: Int, result: ScanResult) {
            val address = result.device?.address ?: return
            val name = result.device?.name ?: "(unknown)"
            foundDevices[address] = ScanFormatter.format(name, address, result.rssi)
            runOnUiThread { renderResults() }
        }

        override fun onScanFailed(errorCode: Int) {
            runOnUiThread {
                statusText.text = "Scan failed (errorCode=$errorCode)"
                scanning = false
                scanButton.text = "Start Scan"
            }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        statusText = findViewById(R.id.status_text)
        resultsText = findViewById(R.id.results_text)
        scanButton = findViewById(R.id.scan_button)

        val application = application as EmuBLESampleApplication
        val env = application.emubleEnvironment
        statusText.text = listOf(
            "EmuBLE.init(this) -> Environment(",
            "  applicationId=${env.applicationId},",
            "  emulator=${env.emulator}",
            ")",
            "scannerAvailable=${scanner != null}",
        ).joinToString("\n")

        scanButton.setOnClickListener {
            if (scanning) stopScan() else startScan()
        }
    }

    override fun onPause() {
        super.onPause()
        if (scanning) stopScan()
    }

    private fun hasScanPermission(): Boolean {
        val permission = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            Manifest.permission.BLUETOOTH_SCAN
        } else {
            Manifest.permission.ACCESS_FINE_LOCATION
        }
        return checkSelfPermission(permission) == PackageManager.PERMISSION_GRANTED
    }

    private fun startScan() {
        if (!hasScanPermission()) {
            val permission = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                Manifest.permission.BLUETOOTH_SCAN
            } else {
                Manifest.permission.ACCESS_FINE_LOCATION
            }
            requestPermissions(arrayOf(permission), REQUEST_SCAN_PERMISSION)
            return
        }
        val leScanner = scanner
        if (leScanner == null) {
            statusText.text = "BLE scanner unavailable on this device"
            return
        }
        foundDevices.clear()
        renderResults()
        leScanner.startScan(null, ScanSettings.Builder()
            .setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY)
            .build(), scanCallback)
        scanning = true
        scanButton.text = "Stop Scan"
        statusText.text = "${statusText.text}\nScanning..."
    }

    private fun stopScan() {
        if (hasScanPermission()) {
            scanner?.stopScan(scanCallback)
        }
        scanning = false
        scanButton.text = "Start Scan"
    }

    private fun renderResults() {
        resultsText.text = if (foundDevices.isEmpty()) {
            "No devices found yet"
        } else {
            foundDevices.values.joinToString("\n")
        }
    }

    companion object {
        private const val REQUEST_SCAN_PERMISSION = 1001
    }
}

object ScanFormatter {
    fun format(name: String, address: String, rssi: Int): String =
        "$name [$address] RSSI=$rssi dBm"
}
