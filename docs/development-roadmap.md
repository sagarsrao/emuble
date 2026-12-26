# Development Roadmap

This roadmap is proposed. All milestones are planned; no BLE implementation or test results currently exist. Sequence and scope may change after platform feasibility work.

## 1. Establish Project Foundations

Choose and document repository build tooling, supported language and toolchain versions, module boundaries, contribution workflow, and protocol versioning policy. Add CI only after commands and environments are verified.

## 2. Validate Platform Feasibility

Create written findings for Android Emulator Bluetooth integration (including Bumble's `android-netsim` transport), iOS Simulator constraints, a macOS host-side BLE agent using CoreBluetooth, Windows Bluetooth APIs, and Linux BlueZ D-Bus. Start with Android's documented Bluetooth Classic/BLE profile listing for API level 31+ and Apple's documented lack of Bluetooth hardware in Simulator; separately verify emulator-version requirements for Netsim features, prerequisites, permissions, limitations, and what cannot be supported. Define and threat-model the proposed iOS Simulator-to-macOS-agent channel before implementation. Do not present research as functioning integration.

## 3. Define Contracts and Capability Model

Specify versioned SDK-to-host messages, capability detection per role and BLE operation, error behavior, lifecycle, pairing/bonding state handling, and native fallback expectations. Review security and backward-compatibility needs before stabilizing public contracts.

## 4. Build a Narrow Vertical Slice

Select one verified platform path and a small Central workflow. Implement only after feasibility is demonstrated, then add unit and integration coverage and a sample that exercises real behavior.

## 5. Expand Roles and BLE Workflows

Evaluate and add Peripheral behavior and the planned scanning, advertising, connection, pairing, bonding, GATT read/write, notification, and indication workflows one capability at a time. Track platform support separately and test each claim.

## 6. Compatibility, Fallback, and Release Readiness

Add compatibility tests for emulator/simulator and physical-device fallback scenarios. Document limitations, security properties, setup, and verified build/test commands before publishing a release or claiming support.
