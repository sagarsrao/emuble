import XCTest
@testable import EmuBLECentralSample

final class SampleBootstrapTests: XCTestCase {
    func test_start_initializes_emuble_runtime() {
        let env = SampleBootstrap.start()
        XCTAssertFalse(env.bundleIdentifier.isEmpty)
    }
}
