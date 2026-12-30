import XCTest
@testable import EmuBLERuntime

final class EmuBLETests: XCTestCase {
    func test_initialize_records_environment() {
        let env = EmuBLE.initialize()
        XCTAssertEqual(EmuBLE.environment, env)
        XCTAssertFalse(env.bundleIdentifier.isEmpty)
    }

    func test_detectEnvironment_preserves_bundle_identifier() {
        let env = EmuBLE.detectEnvironment(bundleIdentifier: "com.example.bleapp")
        XCTAssertEqual(env.bundleIdentifier, "com.example.bleapp")
    }

    #if os(macOS)
    func test_detectEnvironment_reports_macos_host() {
        let env = EmuBLE.detectEnvironment(bundleIdentifier: "com.example.bleapp")
        XCTAssertTrue(env.isMacOS)
        XCTAssertFalse(env.isSimulator)
    }
    #endif
}
