import Foundation

/// Diagnostic snapshot returned by `EmuBLE.initialize()`.
public struct EmuBLEEnvironment: Equatable, Sendable {
    /// Running process bundle identifier.
    public let bundleIdentifier: String
    /// True when built and running in the iOS Simulator.
    public let isSimulator: Bool
    /// True when running on macOS host.
    public let isMacOS: Bool

    public init(bundleIdentifier: String, isSimulator: Bool, isMacOS: Bool) {
        self.bundleIdentifier = bundleIdentifier
        self.isSimulator = isSimulator
        self.isMacOS = isMacOS
    }
}

/// iOS entry point for EmuBLE initialization and environment detection.
///
/// Call `EmuBLE.initialize()` from your app's startup path (for example
/// `AppDelegate.application(_:didFinishLaunchingWithOptions:)` or a SwiftUI
/// `@main` app initializer).
///
/// Important limitations:
/// - `initialize()` performs diagnostics only. It does NOT intercept or replace
///   `CoreBluetooth` classes (`CBCentralManager`, `CBPeripheral`, etc.).
/// - Apple lists Bluetooth hardware as unsupported in iOS Simulator. A host-side
///   BLE agent and app-to-agent channel would be required for a future Simulator
///   bridge; that integration is not implemented.
public enum EmuBLE {
    private static var cachedEnvironment: EmuBLEEnvironment?

    /// Initializes EmuBLE diagnostics and returns the detected environment.
    /// Safe to call multiple times; refreshes the cached snapshot on each call.
    @discardableResult
    public static func initialize() -> EmuBLEEnvironment {
        let environment = detectEnvironment(bundleIdentifier: Bundle.main.bundleIdentifier ?? "unknown")
        cachedEnvironment = environment
        return environment
    }

    /// Returns the most recent environment recorded by `initialize()`, if any.
    public static var environment: EmuBLEEnvironment? { cachedEnvironment }

    /// Pure environment detection helper (testable without host dependencies).
    public static func detectEnvironment(bundleIdentifier: String) -> EmuBLEEnvironment {
        #if targetEnvironment(simulator)
        let simulator = true
        #else
        let simulator = false
        #endif

        #if os(macOS)
        let macOS = true
        #else
        let macOS = false
        #endif

        return EmuBLEEnvironment(
            bundleIdentifier: bundleIdentifier,
            isSimulator: simulator,
            isMacOS: macOS
        )
    }
}
