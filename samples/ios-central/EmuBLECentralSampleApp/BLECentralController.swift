import Foundation
import CoreBluetooth

/// Native CoreBluetooth central used by the iOS sample.
///
/// EmuBLE does not intercept or replace CoreBluetooth. This controller exists so the
/// sample can demonstrate real BLE scanning on a physical iOS device, while reporting
/// the simulator's lack of Bluetooth hardware explicitly instead of faking results.
final class BLECentralController: NSObject, ObservableObject, CBCentralManagerDelegate {
    @Published private(set) var stateDescription: String = "Initializing..."
    @Published private(set) var isScanning: Bool = false
    @Published private(set) var devices: [ScannedDevice] = []

    private var manager: CBCentralManager!
    private var shouldScanWhenReady = false

    struct ScannedDevice: Identifiable, Equatable {
        let id: UUID
        let name: String
        let rssi: Int

        init(id: UUID, name: String, rssi: Int) {
            self.id = id
            self.name = name
            self.rssi = rssi
        }
    }

    override init() {
        super.init()
        manager = CBCentralManager(delegate: self, queue: .main)
    }

    func startScan() {
        devices = []
        switch manager.state {
        case .poweredOn:
            shouldScanWhenReady = true
            beginScan()
        case .unsupported:
            stateDescription = "Bluetooth hardware is unsupported in iOS Simulator. Run on a physical iOS device to scan real BLE peripherals."
            isScanning = false
        default:
            shouldScanWhenReady = true
            stateDescription = "Bluetooth is not ready (state \(manager.state.rawValue)); waiting..."
        }
    }

    func stopScan() {
        shouldScanWhenReady = false
        manager.stopScan()
        isScanning = false
        stateDescription = "Scan stopped"
    }

    func centralManagerDidUpdateState(_ central: CBCentralManager) {
        switch central.state {
        case .poweredOn:
            stateDescription = "CoreBluetooth powered on"
            if shouldScanWhenReady {
                beginScan()
            }
        case .unsupported:
            shouldScanWhenReady = false
            isScanning = false
            stateDescription = "Bluetooth hardware is unsupported in iOS Simulator. Run on a physical iOS device to scan real BLE peripherals."
        case .unauthorized:
            shouldScanWhenReady = false
            isScanning = false
            stateDescription = "Bluetooth permission denied. Enable Bluetooth in iOS Settings."
        case .poweredOff:
            shouldScanWhenReady = false
            isScanning = false
            stateDescription = "Bluetooth is off. Turn on Bluetooth in iOS Settings."
        default:
            stateDescription = "CoreBluetooth state: \(central.state.rawValue)"
        }
    }

    func centralManager(
        _ central: CBCentralManager,
        didDiscover peripheral: CBPeripheral,
        advertisementData: [String: Any],
        rssi RSSI: NSNumber
    ) {
        let name = peripheral.name
            ?? advertisementData[CBAdvertisementDataLocalNameKey] as? String
            ?? "(unnamed)"
        let entry = ScannedDevice(id: peripheral.identifier, name: name, rssi: RSSI.intValue)
        if !devices.contains(where: { $0.id == entry.id }) {
            devices.append(entry)
        }
    }

    private func beginScan() {
        manager.scanForPeripherals(
            withServices: nil,
            options: [CBCentralManagerScanOptionAllowDuplicatesKey: false]
        )
        isScanning = true
        stateDescription = "Scanning for BLE peripherals..."
    }
}
