import SwiftUI
import EmuBLERuntime

@main
struct EmuBLECentralSampleApp: App {
    @StateObject private var model = AppModel()

    init() {
        // EmuBLE initialization/diagnostics only. No CoreBluetooth interception.
        let env = EmuBLE.initialize()
        NSLog("EmuBLE.initialize(): bundle=%@ simulator=%@ macOS=%@",
              env.bundleIdentifier,
              env.isSimulator ? "true" : "false",
              env.isMacOS ? "true" : "false")
    }

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(model)
        }
    }
}
