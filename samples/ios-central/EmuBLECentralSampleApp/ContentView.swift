import SwiftUI
import EmuBLERuntime

struct ContentView: View {
    @EnvironmentObject private var model: AppModel
    @StateObject private var ble = BLECentralController()

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    GroupBox(label: Text("EmuBLE initialization")) {
                        VStack(alignment: .leading, spacing: 8) {
                            row("Bundle ID", model.environment.bundleIdentifier)
                            row("Simulator", model.environment.isSimulator ? "true" : "false")
                            row("macOS", model.environment.isMacOS ? "true" : "false")
                        }
                        .frame(maxWidth: .infinity, alignment: .leading)
                    }

                    GroupBox(label: Text("Native CoreBluetooth scan")) {
                        VStack(alignment: .leading, spacing: 12) {
                            Text(ble.stateDescription)
                                .font(.footnote)
                                .foregroundStyle(.secondary)
                                .frame(maxWidth: .infinity, alignment: .leading)

                            HStack {
                                Button(ble.isScanning ? "Stop Scan" : "Start Scan") {
                                    if ble.isScanning {
                                        ble.stopScan()
                                    } else {
                                        ble.startScan()
                                    }
                                }
                                .buttonStyle(.borderedProminent)

                                Button("Re-run initialize()") {
                                    model.refresh()
                                }
                                .buttonStyle(.bordered)
                            }

                            if ble.devices.isEmpty {
                                Text("No devices found yet")
                                    .font(.footnote)
                                    .foregroundStyle(.secondary)
                            } else {
                                VStack(alignment: .leading, spacing: 6) {
                                    ForEach(ble.devices) { device in
                                        Text("\(device.name) [\(device.id.uuidString)] RSSI=\(device.rssi) dBm")
                                            .font(.system(.footnote, design: .monospaced))
                                    }
                                }
                            }
                        }
                        .frame(maxWidth: .infinity, alignment: .leading)
                    }

                    GroupBox(label: Text("Notes")) {
                        Text("EmuBLE.initialize() performs diagnostics only and does not intercept CoreBluetooth or Android Bluetooth APIs. iOS Simulator does not provide Bluetooth hardware; real BLE scanning requires a physical iOS device.")
                            .font(.footnote)
                            .foregroundStyle(.secondary)
                            .frame(maxWidth: .infinity, alignment: .leading)
                    }
                }
                .padding()
            }
            .navigationTitle("EmuBLE iOS Sample")
        }
    }

    private func row(_ label: String, _ value: String) -> some View {
        HStack {
            Text(label)
                .foregroundStyle(.secondary)
            Spacer()
            Text(value)
                .font(.system(.body, design: .monospaced))
        }
    }
}
