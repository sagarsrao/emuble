import Foundation
import EmuBLERuntime

final class AppModel: ObservableObject {
    @Published private(set) var environment: EmuBLEEnvironment

    init() {
        // Read the environment recorded at app startup.
        self.environment = EmuBLE.environment ?? EmuBLE.initialize()
    }

    func refresh() {
        environment = EmuBLE.initialize()
    }
}
