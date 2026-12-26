# Repository Guidelines

## Project Vision and Current Stage

EmuBLE is an open-source, cross-platform BLE compatibility and bridging framework. It aims to let existing Android and iOS apps communicate with physical and virtual BLE devices in emulators and simulators with minimal integration changes. Preserve existing BLE business logic where technically possible, using transparent integration where supported and compatibility fallbacks elsewhere.

This repository is at project initialization. BLE implementation has not started. Do not present planned or unverified behavior as working functionality, and do not invent architecture, build commands, or configuration that is not present in the repository.

## Intended Developer Experience and Platforms

The preferred Android entry point is `EmuBLE.init(this)` from the app's `Application` class; the preferred iOS entry point is `EmuBLE.initialize()`. These are goals, not implemented APIs. Target Android Emulator and iOS Simulator apps, with macOS, Windows, and Linux host support.

Investigate Android Emulator Bluetooth controller integration through Bumble and Android Netsim; macOS CoreBluetooth; Windows Bluetooth APIs; and Linux BlueZ D-Bus. Keep HCI transport and GATT compatibility proxy as separate architectural paths. Plan for BLE Central and Peripheral roles, including scanning, advertising, connections, pairing, bonding, GATT reads and writes, notifications, and indications. Detect capabilities and safely fall back to native BLE on physical devices. Never claim universal interception of Android Bluetooth or iOS CoreBluetooth APIs. Document platform limitations explicitly.

## Engineering Practices

- Use Kotlin for Android SDK components and Swift for iOS SDK components.
- Favor modular, maintainable designs and versioned communication protocols as implementation begins.
- Prioritize security, reliability, and backward compatibility.
- Add unit, integration, and compatibility tests for implemented behavior; do not claim coverage that has not been verified.
- Before changing existing files, understand their purpose. Keep changes small and reviewable, and explain important design decisions.
- Do not create fake implementations or imply that planned integrations have been validated.

## Build, Test, and Contribution Workflow

No build system, test framework, source layout, or commit convention has been established yet. Do not assume commands such as `gradle test` or `swift test` are configured. When adding project infrastructure, document verified setup, build, and test commands here and use the conventions actually established by the repository. Contributions should describe the change, validation performed, and relevant platform limitations; include screenshots only when a visual change makes them useful.
