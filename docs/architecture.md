# Proposed Architecture

## Status

This document records a direction for investigation, not an implemented design. EmuBLE is at project initialization. No module, transport, protocol, or platform integration described here is available yet.

## Component Boundaries

- **App SDKs (`sdk/android`, `sdk/ios`)**: intended to provide app-facing initialization, capability reporting, and BLE workflow integration. Kotlin is the direction for Android components; Swift for iOS.
- **Host integrations (`host/`)**: intended to connect to host BLE facilities. Candidate investigations include macOS CoreBluetooth, Windows Bluetooth APIs, and Linux BlueZ D-Bus. A proposed iOS Simulator bridge would require a macOS host-side agent to access host BLE; the app-to-agent channel and its security model remain undecided.
- **Protocol (`protocol/`)**: intended to define versioned communication between app-side and host-side components.
- **Virtual devices (`virtual-devices/`)**: intended to provide controllable BLE peripherals or fixtures for development and testing.
- **Samples and tests**: intended to demonstrate Central and Peripheral scenarios and validate behavior across supported environments.

## Separate BLE Paths

### HCI transport

An HCI path would connect at the Bluetooth controller interface and carry controller-level commands and events. Android's emulator networking documentation lists Bluetooth Classic and BLE profiles for API level 31+; that API-level entry should not be confused with emulator-version requirements for particular Netsim features. Bumble documents an `android-netsim` transport that can connect a Bumble host stack to a Netsim virtual controller or provide a virtual controller to the Android Bluetooth host stack. These facilities make an Android HCI investigation concrete, but do not establish an EmuBLE implementation or universal availability. Exact emulator versions, launch/configuration requirements, permissions, supported host configurations, and the best integration mode still need validation.

### GATT compatibility proxy

A GATT proxy would adapt supported application-facing GATT operations through an explicit compatibility layer, while a host component communicates with physical or virtual devices. It may be more practical where controller access is unavailable, but has different coverage and cannot be assumed to transparently intercept every Android Bluetooth or iOS CoreBluetooth API use. The precise integration mechanism, platform restrictions, and behavior must be validated.

These paths are separate architectural options and may have different capability profiles. Do not conflate proxy support with HCI controller access or claim one universally covers the other.

## Capability Detection and Fallback

The intended runtime should detect the environment and available capabilities before selecting a path. On physical devices, it should safely preserve or fall back to native BLE behavior. Central and Peripheral workflows, scanning, advertising, connections, pairing, bonding, GATT read/write, notifications, and indications are goals to evaluate individually. Report unsupported cases and platform limitations explicitly; never claim universal API interception.

## Platform Constraints to Validate

- **Android Emulator:** Android's emulator networking documentation lists Bluetooth Classic and BLE profiles for API level 31+. This API-level entry is distinct from emulator-version requirements for particular Netsim features and setup. Bumble documents an `android-netsim` transport, but that does not establish that an EmuBLE HCI transport or GATT proxy works, nor that every host setup exposes the same capabilities. Verify the exact emulator and host configuration before claiming support.
- **iOS Simulator:** Apple's Simulator documentation lists Bluetooth hardware as unsupported. Any EmuBLE simulator path therefore needs a separately validated compatibility mechanism; native CoreBluetooth access in the simulator cannot be assumed. Validate the behavior on the specific Xcode and Simulator versions under consideration.
- **Physical devices and hosts:** Native BLE fallback and each host API integration remain design goals. Detect capabilities and preserve native behavior where a verified EmuBLE path is unavailable.

These constraints are based on platform documentation and are subject to change. Keep version-specific findings and test evidence with future support claims.

## Open Architecture Questions

- Define how the iOS Simulator SDK communicates with a macOS host-side BLE agent, including process discovery, transport, authorization, lifecycle, failure handling, and protocol version negotiation.
- Decide how pairing and bonding state, secrets, permissions, and cleanup are represented across SDK and host boundaries. A GATT proxy must not imply that it can reproduce every platform security behavior.
- Specify capability granularity per role and operation so unsupported Peripheral, pairing, bonding, or notification behavior cannot be inferred from support for basic Central GATT operations.

## Design Priorities

As implementation begins, define versioned protocol contracts, isolate platform-specific code, protect pairing and device data, preserve backward compatibility, and validate each claimed capability with tests on the relevant emulator, simulator, or host.
