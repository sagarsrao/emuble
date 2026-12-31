"""EmuBLE Windows host bridge: WinRT BLE central -> Android Emulator netsim."""

from .bridge import NetsimBridge
from .model import CharacteristicSpec, DeviceMirror, DiscoveredDevice, ServiceSpec
from .netsim import resolve_netsim_transport

__all__ = [
    "CharacteristicSpec",
    "DeviceMirror",
    "DiscoveredDevice",
    "NetsimBridge",
    "ServiceSpec",
    "resolve_netsim_transport",
]
