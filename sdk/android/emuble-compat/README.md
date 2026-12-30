# emuble-compat

## 📋 Planned — Not Yet Implemented

Android GATT compatibility proxy path for adapting supported application BLE interactions.

### Guiding Constraint

**It must not imply universal interception of Android Bluetooth APIs.** Only supported interactions would be adapted; unsupported ones remain native or return explicit errors.

### Intended Responsibilities

- Adapt GATT reads/writes/notifications through an external host bridge when available
- Safe fallback to native Android BLE
- Explicit errors for unsupported features (pairing/bonding, extended advertising, reliable writes, non-ATT L2CAP)

No proxy is implemented. See [`docs/revised-architecture.md`](../../docs/revised-architecture.md).
