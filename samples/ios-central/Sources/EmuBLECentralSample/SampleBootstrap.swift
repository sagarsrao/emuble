import Foundation
import EmuBLERuntime

/// Shows how an iOS app initializes EmuBLE diagnostics at startup.
///
/// The app continues to use CoreBluetooth directly. EmuBLE does not intercept
/// CoreBluetooth, and iOS Simulator does not provide Bluetooth hardware.
public enum SampleBootstrap {
    @discardableResult
    public static func start() -> EmuBLEEnvironment {
        let env = EmuBLE.initialize()
        print("EmuBLE.initialize(): bundle=\(env.bundleIdentifier) " +
              "simulator=\(env.isSimulator) macOS=\(env.isMacOS) " +
              "(diagnostics only; no CoreBluetooth interception)")
        return env
    }
}
