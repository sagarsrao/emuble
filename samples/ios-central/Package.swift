// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "EmuBLEIOSCentralSample",
    platforms: [
        .iOS(.v15),
        .macOS(.v12),
    ],
    products: [
        .library(name: "EmuBLECentralSample", targets: ["EmuBLECentralSample"]),
    ],
    dependencies: [
        // Local in-repo EmuBLE runtime. Replace with a versioned remote package
        // once EmuBLE iOS distribution is published.
        .package(path: "../../sdk/ios/EmuBLERuntime"),
    ],
    targets: [
        .target(
            name: "EmuBLECentralSample",
            dependencies: [
                .product(name: "EmuBLERuntime", package: "EmuBLERuntime"),
            ]
        ),
        .testTarget(
            name: "EmuBLECentralSampleTests",
            dependencies: ["EmuBLECentralSample"]
        ),
    ]
)
