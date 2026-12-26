# EmuBLE

EmuBLE is an open-source, cross-platform Bluetooth Low Energy (BLE) compatibility and bridging framework. Its vision is to help existing Android and iOS applications communicate with physical and virtual BLE devices while running in emulators and simulators, with minimal integration changes and as much reuse of existing BLE business logic as technically possible.

## Goals

- Provide straightforward app integration, ideally through `EmuBLE.init(this)` in an Android `Application` and `EmuBLE.initialize()` on iOS.
- Support BLE Central and Peripheral use cases, including scanning, advertising, connections, pairing, bonding, GATT reads and writes, notifications, and indications.
- Detect environment capabilities and use safe native BLE fallback on physical devices.
- Be transparent where platform capabilities permit, and use compatibility mechanisms elsewhere. Universal interception of Android Bluetooth or iOS CoreBluetooth APIs is not assumed.
- Document platform constraints and validate behavior with unit, integration, and compatibility tests as implementation develops.

## Proposed Architecture

The repository separates Android and iOS SDKs, host integrations, protocol definitions, virtual devices, samples, tests, and documentation. Two possible data paths are kept distinct: an HCI transport path for controller-level integration, and a GATT compatibility proxy path for adapting application-facing BLE behavior. See [docs/architecture.md](docs/architecture.md) for the proposal and tradeoffs. These are design directions, not implemented components.

## Target Platforms

- App environments: Android Emulator and iOS Simulator.
- Host environments: macOS, Windows, and Linux.
- Candidate integrations to investigate: Bumble and Android Netsim, macOS CoreBluetooth, Windows Bluetooth APIs, and Linux BlueZ D-Bus.
- Platform caveats: Android's emulator networking documentation lists Bluetooth Classic and BLE profiles for API level 31+; emulator-version-specific Netsim features and setup still need checking. Bumble documents an `android-netsim` transport for emulator controller integration. These are platform/tool capabilities, not an implemented EmuBLE bridge. Apple lists Bluetooth hardware as unsupported in Simulator. A proposed iOS Simulator bridge would need a macOS host-side BLE agent, likely using CoreBluetooth, but its app-to-agent channel and behavior are not designed or implemented. Neither target is currently supported by this project.

## Development Status

**Project initialization only. No BLE implementation, public SDK API, protocol, build configuration, or automated test suite has been established.** Directory names and module descriptions in this repository communicate intended responsibilities only. Do not treat planned capabilities as available or verified. See the [development roadmap](docs/development-roadmap.md) for incremental milestones.

## Repository Layout

See the module-level README files under `sdk/`, `host/`, `protocol/`, `virtual-devices/`, `samples/`, and `tests/`. No build or test commands are provided until a build system is selected and verified.

## License

EmuBLE is intended to be distributed under the Apache License 2.0. See [LICENSE](LICENSE).
