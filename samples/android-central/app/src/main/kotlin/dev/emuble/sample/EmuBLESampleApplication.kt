package dev.emuble.sample

import android.app.Application
import dev.emuble.runtime.Environment
import dev.emuble.runtime.EmuBLE

class EmuBLESampleApplication : Application() {
    lateinit var emubleEnvironment: Environment
        private set

    override fun onCreate() {
        super.onCreate()
        // Initialization and environment diagnostics only.
        // Does not intercept BluetoothLeScanner or BluetoothGatt.
        emubleEnvironment = EmuBLE.init(this)
    }
}
