// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "EmuBLERuntime",
    platforms: [
        .iOS(.v15),
        .macOS(.v12),
    ],
    products: [
        .library(name: "EmuBLERuntime", targets: ["EmuBLERuntime"]),
    ],
    targets: [
        .target(name: "EmuBLERuntime"),
        .testTarget(name: "EmuBLERuntimeTests", dependencies: ["EmuBLERuntime"]),
    ]
)
