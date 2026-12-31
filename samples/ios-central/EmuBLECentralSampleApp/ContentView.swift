import SwiftUI
import EmuBLERuntime

struct ContentView: View {
    @EnvironmentObject private var model: AppModel

    var body: some View {
        NavigationView {
            VStack(alignment: .leading, spacing: 16) {
                GroupBox(label: Text("EmuBLE initialization")) {
                    VStack(alignment: .leading, spacing: 8) {
                        row("Bundle ID", model.environment.bundleIdentifier)
                        row("Simulator", model.environment.isSimulator ? "true" : "false")
                        row("macOS", model.environment.isMacOS ? "true" : "false")
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                }

                GroupBox(label: Text("Notes")) {
                    Text("This sample calls EmuBLE.initialize() for diagnostics only. EmuBLE does not intercept CoreBluetooth APIs. iOS Simulator does not provide Bluetooth hardware, so real BLE scanning/connection is not supported here.")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }

                Button("Re-run initialize()") {
                    model.refresh()
                }
                .buttonStyle(.borderedProminent)

                Spacer()
            }
            .padding()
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
